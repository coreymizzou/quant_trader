import os, json
from config import CONFIG
from core.decision_engine import build_recommendation, combine_scores
from core.recommendation_schema import Leg
from features.feature_engine import compute_features
from strategies.rules import rules_engine
from ev.ev_engine import option_spread_ev
from risk.risk_engine import PortfolioState, risk_check
from tqdm import tqdm

# Providers (conditional on CONFIG.mode)
if CONFIG.mode.lower() == "tos":
    from data_providers.tos_market import TOSMarket as MarketProvider
    from execution.tos_broker import TOSBroker as BrokerProvider
else:
    from data_providers.tos_market import TOSMarket as MarketProvider
    from execution.broker_stub import BrokerStub as BrokerProvider

from data_providers.mock_sentiment import MockSentiment
from data_providers.mock_congress import MockCongress

ART = os.path.join(os.path.dirname(__file__), "artifacts")
os.makedirs(ART, exist_ok=True)

def run():
    mkt = MarketProvider()
    sen = MockSentiment()
    con = MockCongress()
    broker = BrokerProvider()

    port = PortfolioState()
    recommendations = []

    universe = CONFIG.universe[:20]  # keep modest while TOS endpoints are placeholders

    for ticker in tqdm(universe, desc="Tickers", ncols=90):
        strategies = ["rules"]  # extend later
        for strat in tqdm(strategies, desc=f"{ticker} strategies", leave=False, ncols=90):
            try:
                q = mkt.get_quote(ticker)
                quote = q.price if hasattr(q, 'price') else q['price']
                chain = mkt.get_options_chain(ticker)
            except NotImplementedError as e:
                print(f"[WARN] TOS placeholder not implemented yet for {ticker}: {e}")
                break

            sent = sen.get_sentiment(ticker)
            flow = con.get_flow(ticker)
            feat = compute_features(ticker, quote, chain, sent, flow)

            decision = rules_engine(ticker, feat, chain)
            if not decision:
                continue

            legs = decision.legs
            if decision.structure == "call_debit_spread":
                lower_k = legs[0].strike; upper_k = legs[1].strike
                ev, max_loss, max_gain, be = option_spread_ev(quote, 0.01, 0.3, 14/365, lower_k, upper_k, qty=legs[0].qty, credit=False)
                greeks = {"delta": 0.35, "vega": 0.12, "theta": -7.0}
            else:
                lower_k = legs[0].strike; upper_k = legs[1].strike
                ev, max_loss, max_gain, be = option_spread_ev(quote, 0.01, 0.35, 14/365, upper_k, lower_k, qty=legs[0].qty, credit=True)
                greeks = {"delta": 0.20, "vega": -0.10, "theta": 5.0}

            max_risk = CONFIG.risk_equity * CONFIG.max_trade_risk_pct
            if max_loss > max_risk:
                for l in legs: l.qty = 1
                max_loss = max_risk

            if not risk_check(port, 150.0, 300.0):
                continue

            score = combine_scores(decision.base_score, feat.sentiment, feat.congress_bias,
                                   {"sentiment": CONFIG.sentiment_weight, "congress": CONFIG.congress_weight}, event_bias=feat.event_bias)

            rec = build_recommendation(
                ticker=ticker,
                structure=decision.structure,
                legs=legs,
                base_score=score,
                confidence=decision.confidence,
                ev_usd=ev,
                win_prob=0.55,
                breakeven=be,
                max_loss=max_loss,
                max_gain=max_gain,
                greeks=greeks,
                entry_limit=decision.entry_limit,
                rationale=decision.rationale + [f"Sentiment={feat.sentiment} v={feat.sentiment_velocity}", f"CongressBias={feat.congress_bias}", f"EventBias={feat.event_bias}", f"IVR={round(feat.ivr,2)} Liquidity={round(feat.liquidity,2)}"],
                alerts=decision.alerts
            )

            try:
                broker.preview_order(rec)
            except NotImplementedError:
                pass

            recommendations.append(json.loads(rec.to_json()))
            break  # stop after first viable strategy for this ticker

    out = os.path.join(ART, "recommendations.json")
    with open(out, "w") as f:
        json.dump(recommendations, f, indent=2)
    print(f"Created {out} with {len(recommendations)} recommendations.")

if __name__ == '__main__':
    run()
