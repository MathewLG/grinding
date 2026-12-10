def generate(rng, n=3, target=None, nums=None):
    """n distinct numbers in 1..12 (or the given nums) and a target in 1..15 (or the given target)."""
    if nums is None:
        nums = rng.sample(range(1, 13), max(1, min(n, 12)))
    return {"nums": list(nums), "target": rng.randint(1, 15) if target is None else target}
