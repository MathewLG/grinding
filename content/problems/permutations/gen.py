def generate(rng, n=3, lo=-10, hi=10):
    """n distinct integers."""
    n = max(1, min(n, hi - lo + 1))
    return {"nums": rng.sample(range(lo, hi + 1), n)}
