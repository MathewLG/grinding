def generate(rng, n=8, hi=10, trend=None):
    """n daily prices in 0..hi. trend='down' makes a falling market (answer 0)."""
    n = max(1, n)
    prices = [rng.randint(0, hi) for _ in range(n)]
    if trend == "down":
        prices.sort(reverse=True)
    return {"prices": prices}
