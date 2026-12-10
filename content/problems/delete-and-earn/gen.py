def generate(rng, n=6, hi=None):
    """n values in 1..hi (default about n), so neighbours and repeats are common."""
    n = max(1, n)
    hi = hi or max(2, n)
    return {"nums": [rng.randint(1, hi) for _ in range(n)]}
