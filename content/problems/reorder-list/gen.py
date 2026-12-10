def generate(rng, n=6, lo=1, hi=9):
    return {"head": [rng.randint(lo, hi) for _ in range(max(1, n))]}
