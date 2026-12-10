def generate(rng, n=6, k=0, lo=-10**4, hi=10**4):
    """n values (duplicates likely for small n) and 1 ≤ k ≤ n."""
    n = max(1, n)
    span = hi - lo if n > 20 else 6
    base = rng.randint(lo, hi - span)
    nums = [base + rng.randint(0, span) for _ in range(n)]
    return {"nums": nums, "k": k or rng.randint(1, n)}
