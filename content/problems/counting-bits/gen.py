def generate(rng, n=8, exact=False):
    """An n from 0 to the given size (exactly the size with exact)."""
    return {"n": max(0, n) if exact else rng.randint(0, max(0, n))}
