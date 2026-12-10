def generate(rng, n=6, lo=-20, hi=20, big=False):
    """Sorted distinct values and a target that may be present, missing, or beyond either end.
    big=True targets one past the end (worst case for a linear scan)."""
    n = max(1, n)
    span = max(hi - lo + 1, 2 * n + 2)
    nums = sorted(rng.sample(range(lo, lo + span), n))
    if big:
        return {"nums": nums, "target": nums[-1] + 1}
    r = rng.random()
    if r < 0.4:
        target = rng.choice(nums)
    elif r < 0.55:
        target = nums[0] - rng.randint(1, 3)
    elif r < 0.7:
        target = nums[-1] + rng.randint(1, 3)
    else:
        target = rng.randint(nums[0], nums[-1])
    return {"nums": nums, "target": target}
