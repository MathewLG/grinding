def generate(rng, n=6, lo=1, hi=9, k=None):
    """A list of n values and its key "n": the position from the end to remove (random in 1..n unless k is given;
    1 in 5 random picks removes the head)."""
    size = max(1, n)
    if k is None:
        k = size if rng.random() < 0.2 else rng.randint(1, size)
    return {"head": [rng.randint(lo, hi) for _ in range(size)], "n": k}
