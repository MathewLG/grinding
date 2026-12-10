def generate(rng, n=6, lo=-20, hi=20, k=None):
    """n distinct sorted values rotated right by k (random when not given; k = 0 means not rotated)."""
    n = max(1, n)
    span = max(hi - lo + 1, 2 * n)
    nums = sorted(rng.sample(range(lo, lo + span), n))
    if k is None:
        k = rng.randrange(n)
    k %= n
    return {"nums": nums[n - k:] + nums[:n - k]}
