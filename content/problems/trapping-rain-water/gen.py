def generate(rng, n=8, hi=5):
    """n bar heights in 0..hi."""
    n = max(1, n)
    return {"height": [rng.randint(0, hi) for _ in range(n)]}
