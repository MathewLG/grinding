def generate(rng, n=8, runs=None, lo=-50, hi=50, dups=None):
    """About n integers built from a few runs of consecutive values, shuffled, plus optional duplicates."""
    if n <= 0 or (n <= 12 and rng.random() < 0.1):
        return {"nums": []}
    if dups is None:
        dups = rng.randint(0, 2) if n <= 12 else 0
    if runs is None:
        runs = rng.randint(1, max(1, min(4, n)))
    runs = max(1, min(runs, n))
    sizes = [1] * runs
    for _ in range(n - runs):
        sizes[rng.randrange(runs)] += 1
    nums, start = [], rng.randint(lo, lo + 5)
    for s in sizes:
        nums += list(range(start, start + s))
        start += s + rng.randint(2, 6)  # leave a gap so runs don't merge
    for _ in range(dups):
        nums.append(rng.choice(nums))
    rng.shuffle(nums)
    return {"nums": nums}
