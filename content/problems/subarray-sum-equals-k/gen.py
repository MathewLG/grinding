def generate(rng, n=6, lo=-3, hi=3, k=None):
    n = max(1, n)
    nums = [rng.randint(lo, hi) for _ in range(n)]
    if k is None:
        i = rng.randrange(n)
        j = rng.randrange(i, n)
        k = sum(nums[i:j + 1]) if rng.random() < 0.8 else rng.randint(lo, hi)
    return {"nums": nums, "k": k}
