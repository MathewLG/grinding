def generate(rng, n=5, lo=-9, hi=9, last=False):
    """n distinct-ish pairs plus one single value, shuffled (with last, the single value comes last)."""
    n = max(0, n)
    vals = rng.sample(range(lo, hi + 1), min(n + 1, hi - lo + 1)) if hi - lo + 1 > n else list(range(n + 1))
    single, pairs = vals[0], vals[1:]
    nums = pairs + pairs
    rng.shuffle(nums)
    if last:
        nums.append(single)
    else:
        nums.insert(rng.randint(0, len(nums)), single)
    return {"nums": nums}
