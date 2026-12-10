def generate(rng, n=4, m=0, cols=0):
    """An m × cols grid (defaults: random sizes from 1 to n)."""
    n = max(1, n)
    return {"m": m or rng.randint(1, n), "n": cols or rng.randint(1, n)}
