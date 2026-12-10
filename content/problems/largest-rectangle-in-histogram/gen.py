def generate(rng, n=6, hi=6):
    """n bar heights in 0..hi."""
    n = max(1, n)
    return {"heights": [rng.randint(0, hi) for _ in range(n)]}
