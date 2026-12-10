def generate(rng, n=None):
    """numRows in 1..12 (or the given n)."""
    return {"numRows": rng.randint(1, 12) if n is None else n}
