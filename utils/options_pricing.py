import math
def norm_cdf(x: float) -> float:
    return 0.5*(1+math.erf(x/math.sqrt(2)))
def norm_pdf(x: float) -> float:
    return (1.0/math.sqrt(2*math.pi))*math.exp(-0.5*x*x)
def black_scholes_price(s, k, t, r, sigma, call=True):
    if t <= 0 or sigma <= 0 or s <= 0 or k <= 0:
        return max(0.0, s-k) if call else max(0.0, k-s)
    d1 = (math.log(s/k) + (r + 0.5*sigma*sigma)*t) / (sigma*math.sqrt(t))
    d2 = d1 - sigma*math.sqrt(t)
    return s*norm_cdf(d1) - k*math.exp(-r*t)*norm_cdf(d2) if call else k*math.exp(-r*t)*norm_cdf(-d2) - s*norm_cdf(-d1)
def black_scholes_greeks(s, k, t, r, sigma, call=True):
    if t <= 0 or sigma <= 0 or s <= 0 or k <= 0:
        return {"delta":0.0,"gamma":0.0,"theta":0.0,"vega":0.0}
    d1 = (math.log(s/k) + (r + 0.5*sigma*sigma)*t) / (sigma*math.sqrt(t))
    delta = norm_cdf(d1) if call else (norm_cdf(d1) - 1)
    gamma = norm_pdf(d1) / (s*sigma*math.sqrt(t))
    vega = s*norm_pdf(d1)*math.sqrt(t) / 100.0
    theta = -(s*norm_pdf(d1)*sigma/(2*math.sqrt(t)))
    return {"delta":delta,"gamma":gamma,"theta":theta,"vega":vega}
