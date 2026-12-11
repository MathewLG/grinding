def generate(rng, n=4, lo=-9, hi=9):
    """A triangle of n rows with values in lo..hi."""
    n = max(1, n)
    return {"triangle": [[rng.randint(lo, hi) for _ in range(r + 1)] for r in range(n)]}
