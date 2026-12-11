def generate(rng, n=3, lo=-20, hi=20):
    """n numbers that each appear three times, plus one that appears once, shuffled."""
    n = max(0, n)
    vals = rng.sample(range(lo, hi + 1), min(n + 1, hi - lo + 1))
    single, triples = vals[0], vals[1:]
    nums = [single] + [x for x in triples for _ in range(3)]
    rng.shuffle(nums)
    return {"nums": nums}
