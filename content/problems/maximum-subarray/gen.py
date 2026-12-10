def generate(rng, n=8, lo=-10, hi=10):
    """n integers from lo to hi."""
    return {"nums": [rng.randint(lo, hi) for _ in range(max(1, n))]}
