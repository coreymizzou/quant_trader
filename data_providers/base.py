from typing import List
from dataclasses import dataclass

@dataclass
class Quote:
    ticker: str
    price: float
    time: str

@dataclass
class OptionContract:
    ticker: str
    type: str
    strike: float
    expiry: str
    bid: float
    ask: float
    iv: float
    delta: float
    gamma: float
    theta: float
    vega: float
    open_interest: int
    volume: int

class MarketDataProvider:
    def get_quote(self, ticker: str) -> Quote: ...
    def get_options_chain(self, ticker: str) -> List[OptionContract]: ...
