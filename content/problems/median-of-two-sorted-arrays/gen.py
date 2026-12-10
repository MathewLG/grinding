def generate(rng, n=6, lo=-30, hi=30, empty=None):
    """Two sorted lists with n elements in total (duplicates allowed). Sometimes one of them is empty."""
    n = max(1, n)
    if empty is None:
        empty = rng.random() < 0.15
    k = 0 if empty else rng.randint(0, n)
    vals = [rng.randint(lo, hi) for _ in range(n)]
    a, b = sorted(vals[:k]), sorted(vals[k:])
    if rng.random() < 0.5:
        a, b = b, a
    return {"nums1": a, "nums2": b}
