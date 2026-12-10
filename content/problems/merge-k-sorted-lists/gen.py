def generate(rng, n=6, k=None, lo=0, hi=5):
    """k sorted lists holding n values in total (some lists may be empty; small values, so ties are common)."""
    k = k if k is not None else rng.randint(0, 4)
    if k == 0:
        return {"lists": []}
    vals = [rng.randint(lo, hi) for _ in range(max(0, n))]
    parts = [[] for _ in range(k)]
    for x in vals:
        parts[rng.randrange(k)].append(x)
    return {"lists": [sorted(p) for p in parts]}
