def generate(rng, n=10, lo=-10**9, hi=10**9):
    """n distinct-ish values with exactly one valid pair, placed far apart (worst case for brute force)."""
    n = max(2, n)
    nums = rng.sample(range(lo // 2, hi // 2), n) if hi - lo > 4 * n else [rng.randint(lo // 2, hi // 2) for _ in range(n)]
    i, j = n - 2, n - 1
    target = nums[i] + nums[j]
    # Make sure no earlier pair also sums to target: shift other values far away.
    seen = set()
    for k in range(n - 2):
        while (target - nums[k]) in seen or nums[k] in seen or target - nums[k] in (nums[i], nums[j]):
            nums[k] += 7
        seen.add(nums[k])
    return {"nums": nums, "target": target}
