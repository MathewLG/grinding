def generate(rng, n=9, lo=-10**9, hi=10**9, shuffle=True):
    """n values where one value fills just over half the slots. Unshuffled, the other values come first, all
    distinct, so a brute force that counts each value in turn does the most work before reaching the majority."""
    n = max(1, n)
    k = n // 2 + 1
    m = rng.randint(lo, hi)
    span = hi - lo + 1
    if span > 4 * n:
        others = [x for x in rng.sample(range(lo, hi + 1), n - k + 1) if x != m][: n - k]
    else:
        others = [rng.randint(lo, hi) for _ in range(n - k)]
        others = [x if x != m else (x + 1 if x < hi else x - 1) for x in others]
    nums = others + [m] * k
    if shuffle:
        rng.shuffle(nums)
    return {"nums": nums}
