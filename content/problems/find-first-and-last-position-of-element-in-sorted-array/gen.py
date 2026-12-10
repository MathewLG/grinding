def generate(rng, n=8, hi=None, present=None, run=None):
    """Sorted values with repeats; target present (maybe in a long run) or missing.
    run=k builds a long run of k copies of the target in the middle (perf)."""
    n = max(1, n)
    if run:
        left = (n - run) // 2
        nums = list(range(left)) + [left] * run + list(range(left + 1, left + 1 + n - run - left))
        return {"nums": nums, "target": left}
    hi = hi if hi is not None else max(2, n // 2)
    nums = sorted(rng.randint(0, hi) for _ in range(n))
    if present is None:
        present = rng.random() < 0.7
    target = rng.choice(nums) if present else rng.choice([-1, hi + 1, rng.randint(0, hi)])
    return {"nums": nums, "target": target}
