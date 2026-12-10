def generate(rng, n=6, lo=-4, hi=4, zeros=None, big=20):
    """n integers. Large inputs are mostly ±1 with at most `big` larger values, so products stay small."""
    n = max(2, n)
    if n <= 12:
        nums = [rng.randint(lo, hi) for _ in range(n)]
        if zeros is not None:
            nums = [x if x != 0 else rng.choice([1, -1, 2]) for x in nums]
            for i in rng.sample(range(n), min(zeros, n)):
                nums[i] = 0
        return {"nums": nums}
    nums = [rng.choice([1, -1]) for _ in range(n)]
    for i in rng.sample(range(n), min(big, n)):
        nums[i] = rng.choice([2, -2, 3])
    for i in rng.sample(range(n), min(zeros or 0, n)):
        nums[i] = 0
    return {"nums": nums}
