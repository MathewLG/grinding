def generate(rng, n=6, hi=10):
    """n daily prices in 0..hi."""
    return {"prices": [rng.randint(0, hi) for _ in range(max(1, n))]}
