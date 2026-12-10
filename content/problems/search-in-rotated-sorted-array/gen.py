def generate(rng, n=6, lo=-20, hi=20, k=None, present=None, target_last=False):
    """n distinct sorted values rotated right by k, plus a target that may or may not be present."""
    n = max(1, n)
    span = max(hi - lo + 1, 2 * n + 2)
    nums = sorted(rng.sample(range(lo, lo + span), n))
    if k is None:
        k = rng.randrange(n)
    k %= n
    nums = nums[n - k:] + nums[:n - k]
    if target_last:
        return {"nums": nums, "target": nums[-1]}
    if present is None:
        present = rng.random() < 0.6
    if present:
        return {"nums": nums, "target": rng.choice(nums)}
    have = set(nums)
    return {"nums": nums, "target": rng.choice([x for x in range(min(nums) - 2, max(nums) + 3) if x not in have])}
