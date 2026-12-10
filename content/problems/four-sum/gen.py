def generate(rng, n=7, lo=-4, hi=4, target=None):
    """n integers from a small range, so quadruplets and duplicates are common."""
    n = max(4, n)
    nums = [rng.randint(lo, hi) for _ in range(n)]
    if target is None:
        target = sum(rng.sample(nums, 4)) if rng.random() < 0.8 else rng.randint(4 * lo, 4 * hi)
    return {"nums": nums, "target": target}
