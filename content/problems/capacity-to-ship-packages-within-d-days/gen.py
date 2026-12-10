def generate(rng, n=5, hi=10, days=None):
    n = max(1, n)
    weights = [rng.randint(1, hi) for _ in range(n)]
    if days is None:
        days = rng.randint(1, n)
    return {"weights": weights, "days": days}
