def generate(rng, n=6, hi=20):
    """n values in 1..hi (repeats allowed)."""
    return {"nums": [rng.randint(1, hi) for _ in range(max(1, n))]}
