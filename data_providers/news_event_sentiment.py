import datetime as dt
from typing import List, Dict
from dataclasses import dataclass
from data_providers.event_sources import TwitterXClient, NewsAPIClient, GDELTClient, WhiteHouseRSS

def simple_sentiment_heuristic(text: str) -> float:
    t = text.lower()
    pos = sum(w in t for w in ["support","invest","positive","jobs","growth","bullish","cut tariffs","lower taxes"])
    neg = sum(w in t for w in ["tariff","sanction","war","conflict","investigation","raise taxes","ban","restrict"])
    score = (pos - neg) / 3.0
    return max(-1.0, min(1.0, score))

def time_decay(hours_ago: float, half_life_hours: float = 12.0) -> float:
    return 0.5 ** (hours_ago / half_life_hours)

@dataclass
class EventBiasConfig:
    half_life_hours: float = 12.0
    lookback_hours: float = 48.0

class NewsEventSentiment:
    def __init__(self, x_bearer: str = None, news_api_key: str = None, cfg: EventBiasConfig = EventBiasConfig()):
        self.x = TwitterXClient(x_bearer)
        self.news = NewsAPIClient(news_api_key)
        self.gdelt = GDELTClient()
        self.wh = WhiteHouseRSS()
        self.cfg = cfg

    def _collect_raw_events(self) -> List[Dict]:
        since = (dt.datetime.utcnow() - dt.timedelta(hours=self.cfg.lookback_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        events: List[Dict] = []
        events += self.x.fetch_presidential_tweets(since)
        events += self.news.fetch_headlines("(President OR White House OR tariff OR sanctions)", since)
        events += self.gdelt.fetch_events("(President OR tariffs OR sanctions OR executive order)", since)
        events += self.wh.fetch_releases(since)
        return events

    def _score_event(self, e: Dict) -> float:
        try:
            t = dt.datetime.strptime(e.get("timestamp"), "%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            return 0.0
        hours = (dt.datetime.utcnow() - t).total_seconds()/3600.0
        if hours > self.cfg.lookback_hours:
            return 0.0
        s = simple_sentiment_heuristic(e.get("text",""))
        return s * time_decay(hours, self.cfg.half_life_hours)

    def get_sector_event_bias(self, sector: str) -> float:
        if not sector:
            return 0.0
        events = self._collect_raw_events()
        if not events:
            return 0.0
        sector_kw = {
            "Semiconductors": ["chip","semiconductor","export control","foundry","wafer"],
            "AI_Growth": ["ai","artificial intelligence","llm","cloud"],
            "MegaTech": ["big tech","platform","antitrust"],
            "EV_Energy": ["ev","electric vehicle","battery","solar","renewable"],
            "Energy": ["oil","gas","opec","energy"],
            "Defense": ["defense","missile","contract","dod"],
            "Fintech": ["crypto","bitcoin","banking","payments"],
            "Biotech": ["drug","trial","fda","biotech"],
            "Consumer": ["retail","consumer","holiday"],
            "Index": ["market","s&p","dow","nasdaq"]
        }
        keywords = sector_kw.get(sector, [])
        scores = []
        for e in events:
            text = (e.get("text") or "").lower()
            if any(kw in text for kw in keywords):
                scores.append(self._score_event(e))
        if not scores:
            return 0.0
        s = sum(scores)/max(1,len(scores))
        return max(-1.0, min(1.0, round(s, 3)))
