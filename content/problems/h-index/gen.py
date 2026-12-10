def generate(rng, n=6, hi=None):
    """n citation counts in 0..hi (default about n)."""
    n = max(1, n)
    hi = n + 2 if hi is None else hi
    return {"citations": [rng.randint(0, hi) for _ in range(n)]}
