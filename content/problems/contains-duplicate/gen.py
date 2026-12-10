def generate(rng, n=10, dup=None):
    """n values; if dup is True, exactly one value repeats (far apart). dup=None picks randomly."""
    n = max(1, n)
    if dup is None:
        dup = rng.random() < 0.5
    nums = rng.sample(range(-10**9, 10**9), n)
    if dup and n >= 2:
        nums[-1] = nums[0]
    return {"nums": nums}
