def generate(rng, n=6, k=None, lo=-9, hi=9):
    n = max(1, n)
    if k is None:
        k = rng.randint(0, 3 * n)
    return {"nums": [rng.randint(lo, hi) for _ in range(n)], "k": k}
