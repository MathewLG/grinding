def generate(rng, n=4, top=9):
    """n balloons (1 ≤ n, capped at 7 for small inputs unless given exactly) with values 0..top."""
    return {"nums": [rng.randint(0, top) for _ in range(max(1, n))]}
