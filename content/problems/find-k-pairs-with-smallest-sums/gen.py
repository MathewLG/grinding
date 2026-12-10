def generate(rng, n=4, m=None, k=None, lo=-5, hi=9):
    n = max(1, n)
    m = max(1, m if m is not None else n + rng.randint(-2, 2))
    nums1 = sorted(rng.randint(lo, hi) for _ in range(n))
    nums2 = sorted(rng.randint(lo, hi) for _ in range(m))
    if k is None:
        k = rng.randint(1, n * m)
    return {"nums1": nums1, "nums2": nums2, "k": k}
