def generate(rng, n=4, top=9):
    """n ≥ 1 houses holding 0..top each."""
    return {"nums": [rng.randint(0, top) for _ in range(max(1, n))]}
