from typing import List, Dict
from core.recommendation_schema import Recommendation, Leg
from datetime import datetime, timezone

def combine_scores(base_score: float, sentiment: float, congress: float, weights: Dict[str, float], event_bias: float = 0.0) -> float:
    score = base_score + weights.get("sentiment",0.1)*sentiment + weights.get("congress",0.05)*congress + 0.2*event_bias
    return max(0.0, min(1.0, score))

def build_recommendation(ticker: str,
                         structure: str,
                         legs: List[Leg],
                         base_score: float,
                         confidence: float,
                         ev_usd: float,
                         win_prob: float,
                         breakeven: float,
                         max_loss: float,
                         max_gain: float,
                         greeks: Dict[str, float],
                         entry_limit: float,
                         rationale: List[str],
                         alerts: List[str]) -> Recommendation:
    now = datetime.now(timezone.utc).astimezone()
    return Recommendation(
        timestamp=now.isoformat(),
        ticker=ticker,
        instrument="options",
        structure=structure,
        legs=legs,
        intent={"entry_limit": entry_limit, "good_for":"DAY", "ladder":{"steps":3,"tick_shift":1}},
        thesis="; ".join(rationale)[:400],
        ev_summary={"ev": round(ev_usd,2), "ev_unit":"USD/trade", "win_prob": round(win_prob,3), "breakeven": round(breakeven,2)},
        risk={"max_loss": round(max_loss,2), "max_gain": round(max_gain,2), **{k: round(v,4) for k,v in greeks.items()}},
        confidence=round(confidence,3),
        score=round(base_score,3),
        exits={"take_profit":0.6,"stop_loss":-0.35,"time_stop_min":45},
        alerts=alerts,
        explain=rationale
    )
