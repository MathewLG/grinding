def generate(rng, n=4, top=9):
    """A list of n ≥ 2 step costs between 0 and top."""
    return {"cost": [rng.randint(0, top) for _ in range(max(2, n))]}
