from dataclasses import dataclass
from typing import List, Optional
from core.recommendation_schema import Leg
from utils.math_utils import clamp

@dataclass
class StrategyDecision:
    structure: str
    legs: List[Leg]
    base_score: float
    confidence: float
    entry_limit: float
    rationale: list
    alerts: list

def pick_verticals(ticker: str, price: float, chain, bullish: bool):
    expiry = sorted({c.expiry for c in chain}, key=lambda x: x)[0] if chain else "2025-11-15"
    lower = round(price * (0.95 if bullish else 1.05), 2)
    upper = round(price * (1.00 if bullish else 0.90), 2)
    qty = 1
    def find_mid(t, k):
        cand = [c for c in chain if c.type==t and abs(c.strike-k)<0.011 and c.expiry==expiry]
        if not cand: return 0.5
        c = cand[0]
        return round((c.bid + c.ask)/2, 2)
    if bullish:
        buy_mid  = find_mid('CALL', lower)
        sell_mid = find_mid('CALL', upper)
        entry = max(0.05, buy_mid - sell_mid)
        legs = [Leg("BUY","CALL",lower, expiry, qty), Leg("SELL","CALL",upper, expiry, qty)]
        structure = "call_debit_spread"
    else:
        sell_mid = find_mid('PUT', lower)
        buy_mid  = find_mid('PUT', upper)
        entry = max(0.05, sell_mid - buy_mid)
        legs = [Leg("SELL","PUT",lower, expiry, qty), Leg("BUY","PUT",upper, expiry, qty)]
        structure = "put_credit_spread"
    return structure, legs, entry

def rules_engine(ticker: str, feat, chain) -> Optional[StrategyDecision]:
    rationale, alerts = [], []
    high_iv = feat.ivr >= 0.7
    hype = feat.is_hype
    bullish = feat.trend + 0.3*feat.sentiment + 0.2*feat.sentiment_velocity + 0.25*feat.event_bias > 0

    if high_iv and not hype:
        structure, legs, entry = pick_verticals(ticker, feat.price, chain, bullish=True)
        base = 0.6 + 0.1*(feat.ivr) - 0.1*(1 - feat.liquidity)
        rationale.append("High IVR; prefer defined-risk credit; adequate liquidity")
    else:
        if bullish:
            structure, legs, entry = pick_verticals(ticker, feat.price, chain, bullish=True)
            base = 0.55 + 0.1*feat.trend + 0.08*feat.sentiment + 0.05*feat.event_bias
            rationale.append("Bullish trend/sentiment + constructive event bias; directional defined-risk")
        else:
            return None

    base = clamp(base, 0, 1)
    confidence = clamp(0.5 + 0.2*feat.liquidity + 0.1*feat.sentiment + 0.1*feat.event_bias, 0, 1)
    if feat.liquidity < 0.4:
        alerts.append("Low liquidity; spreads may be wide")
        base *= 0.85
    return StrategyDecision(structure, legs, base, confidence, round(entry,2), rationale, alerts)
