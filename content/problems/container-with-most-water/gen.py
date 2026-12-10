def generate(rng, n=8, hi=9):
    """n wall heights in 0..hi."""
    n = max(2, n)
    return {"height": [rng.randint(0, hi) for _ in range(n)]}
