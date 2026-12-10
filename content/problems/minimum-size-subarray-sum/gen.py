def generate(rng, n=6, hi=5, target=None):
    n = max(1, n)
    nums = [rng.randint(1, hi) for _ in range(n)]
    if target is None:
        target = rng.randint(1, sum(nums) + 2)
    return {"target": target, "nums": nums}
