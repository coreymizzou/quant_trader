import random
class MockSentiment:
    def __init__(self, seed: int = 7):
        random.seed(seed)
    def get_sentiment(self, ticker: str):
        score = random.uniform(-0.5, 0.9)
        velocity = random.uniform(-0.5, 0.9)
        mentions = int(50 + 1000*random.random())
        return {"score": round(score,3), "velocity": round(velocity,3), "mentions": mentions}
