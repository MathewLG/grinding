def generate(rng, n=None):
    """An index n in 0..20 (or the given n)."""
    return {"n": rng.randint(0, 20) if n is None else n}
