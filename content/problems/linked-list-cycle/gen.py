def generate(rng, n=6, lo=0, hi=3, cycle=None):
    """n values (small range, so duplicates are common) and pos: the index the tail links back to, or -1."""
    n = max(1, n)
    if cycle is None:
        cycle = rng.random() < 0.5
    return {"head": [rng.randint(lo, hi) for _ in range(n)], "pos": rng.randrange(n) if cycle else -1}
