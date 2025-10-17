from dataclasses import dataclass
@dataclass
class PortfolioState:
    net_delta: float = 0.0
    net_vega: float = 0.0
def risk_check(port: PortfolioState, max_delta: float, max_vega: float) -> bool:
    return abs(port.net_delta) <= max_delta and abs(port.net_vega) <= max_vega
