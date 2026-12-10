def generate(rng, n=5, lo=0, hi=9):
    """A list of n values (sometimes empty when n is small)."""
    if n <= 7 and rng.random() < 0.1:
        return {"head": []}
    return {"head": [rng.randint(lo, hi) for _ in range(max(1, n))]}
