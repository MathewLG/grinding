def generate(rng, n=8, k=None, lo=-9, hi=9, falling=False):
    """n integers and a window size 1 ≤ k ≤ n. falling=True gives a decreasing array (every value stays a candidate)."""
    n = max(1, n)
    if k is None:
        k = rng.randint(1, n)
    k = max(1, min(k, n))
    nums = [rng.randint(lo, hi) for _ in range(n)]
    if falling:
        nums.sort(reverse=True)
    return {"nums": nums, "k": k}
