import random
class MockCongress:
    def __init__(self, seed: int = 13):
        random.seed(seed)
    def get_flow(self, ticker: str):
        bias = random.uniform(-0.6, 0.8)
        dollar_sum = 1000 + 1_000_000*random.random()
        days_since = int(1 + 30*random.random())
        return {"bias": round(bias,3), "dollar_sum": round(dollar_sum,2), "days_since": days_since}
