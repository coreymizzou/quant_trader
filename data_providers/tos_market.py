from dataclasses import dataclass
from typing import List, Dict, Any
from data_providers.base import MarketDataProvider, Quote, OptionContract
from data_providers.tos_auth import get_access_token

@dataclass
class TOSMarket(MarketDataProvider):
    def _auth(self) -> str:
        return get_access_token()

    def get_quote(self, ticker: str) -> Quote:
        raise NotImplementedError("TOS get_quote placeholder.")

    def get_options_chain(self, ticker: str) -> List[OptionContract]:
        raise NotImplementedError("TOS get_options_chain placeholder.")

    def get_price_history(self, ticker: str, period: str = "1Y", frequency: str = "daily") -> List[Dict[str, Any]]:
        raise NotImplementedError("TOS get_price_history placeholder.")
