from dataclasses import dataclass, field
from typing import Dict, Tuple

@dataclass
class AppConfig:
    mode: str = "tos"
    universe: Tuple[str, ...] = (
        "SPY","QQQ","IWM","DIA","VIX","GLD","SLV",
        "AAPL","MSFT","NVDA","AMZN","GOOG","META",
        "PLTR","SMCI","SNOW","CRWD","NET","DDOG","AI","PATH","IONQ","SOFI",
        "TSLA","RIVN","LCID","FSR","NIO","CHPT","BLNK","ENPH","RUN",
        "AMD","INTC","MU","AVGO","SMH","ASML","TSM",
        "NVCR","DNA","RXRX","VRTX","MRNA","CRSP","EDIT","EXAS",
        "COIN","HOOD","AFRM","SQ","PYPL","JPM","GS",
        "LMT","RTX","NOC","BA","SPCE","RKLB",
        "SHOP","TGT","NKE","LULU","CROX","BIRK","ULTA",
        "XOM","CVX","SLB","OXY","COP","CCJ","AA","FCX"
    )
    sectors: Dict[str, Tuple[str, ...]] = field(default_factory=lambda: {
        "Index": ("SPY","QQQ","IWM","DIA","VIX","GLD","SLV"),
        "MegaTech": ("AAPL","MSFT","NVDA","AMZN","GOOG","META"),
        "AI_Growth": ("PLTR","SMCI","SNOW","CRWD","NET","DDOG","AI","PATH","IONQ","SOFI"),
        "EV_Energy": ("TSLA","RIVN","LCID","FSR","NIO","CHPT","BLNK","ENPH","RUN"),
        "Semiconductors": ("AMD","INTC","MU","AVGO","SMH","ASML","TSM"),
        "Biotech": ("NVCR","DNA","RXRX","VRTX","MRNA","CRSP","EDIT","EXAS"),
        "Fintech": ("COIN","HOOD","AFRM","SQ","PYPL","JPM","GS"),
        "Defense": ("LMT","RTX","NOC","BA","SPCE","RKLB"),
        "Consumer": ("SHOP","TGT","NKE","LULU","CROX","BIRK","ULTA"),
        "Energy": ("XOM","CVX","SLB","OXY","COP","CCJ","AA","FCX")
    })
    risk_equity: float = 100_000.0
    max_trade_risk_pct: float = 0.02
    max_portfolio_risk_pct: float = 0.20
    trade_timeframe: str = "swing"
    liquidity_filter_enabled: bool = True
    min_option_volume: int = 1_000
    min_open_interest: int = 500
    quant_weight: float = 0.60
    sentiment_weight: float = 0.25
    congress_weight: float = 0.15
    data_dir: str = "./data"
    artifacts_dir: str = "./artifacts"

CONFIG = AppConfig()
