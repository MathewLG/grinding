def generate(rng, n=6, perm=None):
    """Small values around 1..n (with negatives, zeros, repeats and too-big values), or a shuffled 1..n,
    sometimes with one value replaced."""
    n = max(1, n)
    if perm is None:
        perm = rng.random() < 0.4
    if perm:
        nums = list(range(1, n + 1))
        rng.shuffle(nums)
        if rng.random() < 0.3 and n > 1:
            nums[rng.randrange(n)] = rng.randint(-2, n + 2)
        return {"nums": nums}
    return {"nums": [rng.randint(-2, n + 2) for _ in range(n)]}
