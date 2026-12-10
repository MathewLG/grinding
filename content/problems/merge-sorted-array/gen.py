def generate(rng, m=4, n=None, lo=-10, hi=10, n_total=None, worst=False):
    """Sorted nums1 (m values, then n zeros of space) and sorted nums2 (n values).
    With worst=True, nums2 holds the smallest values, so inserting them one by one shifts everything."""
    if n_total is not None:
        m = n_total // 2
        n = n_total - m
    m = max(0, m)
    n = max(0, n if n is not None else rng.randint(0, 4))
    if worst:
        a = sorted(rng.randint(hi // 2, hi) for _ in range(m))
        b = sorted(rng.randint(lo, hi // 2 - 1) for _ in range(n))
    else:
        a = sorted(rng.randint(lo, hi) for _ in range(m))
        b = sorted(rng.randint(lo, hi) for _ in range(n))
    return {"nums1": a + [0] * n, "m": m, "nums2": b, "n": n}
