def generate(rng, n=6, k=None, lo=1, hi=9):
    size = max(1, n)
    return {"head": [rng.randint(lo, hi) for _ in range(size)], "k": k if k is not None else rng.randint(1, size)}
