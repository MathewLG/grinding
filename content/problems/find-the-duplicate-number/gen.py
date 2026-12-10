def generate(rng, n=6, copies=None, dup=None):
    """n + 1 numbers in 1..n where exactly one value repeats (2 or more copies)."""
    n = max(2, n)
    if copies is None:
        copies = 2 if rng.random() < 0.7 else rng.randint(2, n + 1)
    d = dup if dup is not None else rng.randint(1, n)
    others = [v for v in range(1, n + 1) if v != d]
    nums = [d] * copies + rng.sample(others, n + 1 - copies)
    rng.shuffle(nums)
    return {"nums": nums}
