from dataclasses import dataclass
from utils.math_utils import clamp
from config import CONFIG
from data_providers.news_event_sentiment import NewsEventSentiment

@dataclass
class FeatureBundle:
    price: float
    ivr: float
    liquidity: float
    trend: float
    sentiment: float
    sentiment_velocity: float
    congress_bias: float
    is_hype: bool
    event_bias: float

def compute_features(ticker: str, quote: float, chain, sent: dict, congress: dict) -> FeatureBundle:
    total_oi = sum(c.open_interest for c in chain) if chain else 0
    total_vol = sum(c.volume for c in chain) if chain else 0
    spreads = [max(0.0, c.ask - c.bid) for c in chain] if chain else [0.5]
    avg_spread = sum(spreads)/max(1,len(spreads))
    liquidity = clamp((total_oi/50000)*0.5 + (total_vol/50000)*0.3 + (0.2/max(0.05, avg_spread)), 0, 1)

    avg_iv = sum(c.iv for c in chain)/len(chain) if chain else 0.3
    ivr = clamp((avg_iv - 0.15)/(0.9-0.15), 0, 1)

    call_vol = sum(c.volume for c in chain if c.type=='CALL') if chain else 0
    put_vol  = sum(c.volume for c in chain if c.type=='PUT') if chain else 0
    trend = clamp(((call_vol - put_vol)/max(1, call_vol + put_vol)), -1, 1)

    sentiment = clamp(sent.get("score",0.0), -1, 1)
    svel = clamp(sent.get("velocity",0.0), -1, 1)
    cbias = clamp(congress.get("bias",0.0), -1, 1)
    is_hype = (sent.get("mentions",0) > 400) and (sentiment > 0.2 or svel > 0.3)

    # Event-driven bias via placeholder live sources
    sector = next((s for s, tickers in CONFIG.sectors.items() if ticker in tickers), None)
    event_provider = NewsEventSentiment()
    ebias = event_provider.get_sector_event_bias(sector) if sector else 0.0

    return FeatureBundle(price=quote, ivr=ivr, liquidity=liquidity, trend=trend,
                         sentiment=sentiment, sentiment_velocity=svel, congress_bias=cbias, is_hype=is_hype, event_bias=ebias)
