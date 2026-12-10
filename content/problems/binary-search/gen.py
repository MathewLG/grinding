def generate(rng, n=8, present=None, lo=-20, hi=20, last=False):
    """A sorted list of n distinct integers and a target (present or not). last=True targets the final element."""
    n = max(1, n)
    span = max(hi - lo + 1, 2 * n + 2)
    nums = sorted(rng.sample(range(lo, lo + span), n))
    if last:
        return {"nums": nums, "target": nums[-1]}
    if present is None:
        present = rng.random() < 0.6
    if present:
        target = rng.choice(nums)
    else:
        have = set(nums)
        missing = [x for x in range(nums[0] - 2, nums[-1] + 3) if x not in have]
        target = rng.choice(missing)
    return {"nums": nums, "target": target}
