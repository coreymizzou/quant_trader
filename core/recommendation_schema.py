from dataclasses import dataclass, asdict
from typing import List, Dict, Any
import json

@dataclass
class Leg:
    side: str
    type: str
    strike: float
    expiry: str
    qty: int

@dataclass
class Recommendation:
    timestamp: str
    ticker: str
    instrument: str
    structure: str
    legs: List[Leg]
    intent: Dict[str, Any]
    thesis: str
    ev_summary: Dict[str, Any]
    risk: Dict[str, Any]
    confidence: float
    score: float
    exits: Dict[str, Any]
    alerts: List[str]
    explain: List[str]

    def to_json(self) -> str:
        d = asdict(self)
        d["legs"] = [asdict(l) for l in self.legs]
        return json.dumps(d, indent=2)
