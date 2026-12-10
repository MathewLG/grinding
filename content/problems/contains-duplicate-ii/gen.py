def generate(rng, n=6, k=None, distinct=False, hi=None):
    n = max(1, n)
    if k is None:
        k = rng.randint(0, n + 1)
    if distinct:
        nums = list(range(n))
        rng.shuffle(nums)
    else:
        hi = hi if hi is not None else max(1, n // 2 + 1)
        nums = [rng.randint(0, hi) for _ in range(n)]
    return {"nums": nums, "k": k}
