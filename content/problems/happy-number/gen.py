def generate(rng, n=3):
    """A number with up to n + 1 digits (at least 1)."""
    return {"n": rng.randint(1, 10 ** (max(1, n) + 1) - 1)}
