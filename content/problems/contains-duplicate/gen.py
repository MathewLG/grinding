def generate(rng, n=10, dup=None, span=10**9):
    """n values; if dup is True, exactly one value repeats (far apart). dup=None picks randomly."""
    n = max(1, n)
    if dup is None:
        dup = rng.random() < 0.5
    nums = rng.sample(range(-span, span), n) if 2 * span >= n else [rng.randint(-span, span) for _ in range(n)]
    if dup and n >= 2:
        nums[-1] = nums[0]
    return {"nums": nums}
