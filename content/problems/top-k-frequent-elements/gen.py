def generate(rng, n=10, k=None, distinct=None, lo=-10**4, hi=10**4):
    """About n values whose top-k frequencies are strictly above all others, so the answer is unique."""
    if distinct is None:
        distinct = max(1, n // 3)
    distinct = max(1, min(distinct, hi - lo + 1))
    if k is None:
        k = rng.randint(1, max(1, min(3, distinct)))
    k = min(k, distinct)
    values = rng.sample(range(lo, hi + 1), distinct)
    rest = distinct - k
    low = max(1, (n - k * 2) // max(1, rest)) if rest else 1
    low = min(low, 3) if n < 40 else low
    nums = []
    for v in values[k:]:
        nums += [v] * rng.randint(1, low)
    top = low + 1
    for v in values[:k]:
        nums += [v] * rng.randint(top, top + 2)
    rng.shuffle(nums)
    return {"nums": nums, "k": k}
