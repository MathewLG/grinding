def generate(rng, n=5, hi=10, k=None):
    n = max(1, n)
    nums = [rng.randint(0, hi) for _ in range(n)]
    if max(nums) == 0:
        nums[0] = 1
    if k is None:
        k = rng.randint(1, n)
    return {"nums": nums, "k": k}
