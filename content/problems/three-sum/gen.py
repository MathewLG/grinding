def generate(rng, n=6, lo=-4, hi=4):
    """n integers from a small range, so zero-sum triplets and duplicates are common."""
    n = max(3, n)
    if hi - lo < 4:
        lo, hi = -n, n
    return {"nums": [rng.randint(lo, hi) for _ in range(n)]}
