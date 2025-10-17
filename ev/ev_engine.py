def option_spread_ev(s, r, sigma, t_years, lower_k, upper_k, qty, credit=False):
    width = abs(upper_k - lower_k) * 100 * qty
    if credit:
        max_gain = width
        max_loss = 0.6 * width
        breakeven = lower_k
        ev = 0.05 * width
    else:
        max_gain = width
        max_loss = 0.4 * width
        breakeven = lower_k
        ev = 0.08 * width
    return ev, max_loss, max_gain, breakeven
