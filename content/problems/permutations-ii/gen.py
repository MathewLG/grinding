def generate(rng, n=4, values=3):
    """n values drawn from `values` consecutive integers around 0, so duplicates are common."""
    lo = -(values // 2)
    return {"nums": [rng.randint(lo, lo + values - 1) for _ in range(max(1, n))]}
