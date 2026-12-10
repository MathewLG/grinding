def generate(rng, n=4, pool=(-3, -2, -1, 0, 1, 2, 3)):
    """n ≥ 1 small integers (zeros and negatives included) so products stay small."""
    return {"nums": [rng.choice(pool) for _ in range(max(1, n))]}
