def generate(rng, n=3, lo=-10, hi=10, spread=0):
    """n integers with repeats likely (values from a range of `spread` + 1, default about n / 2)."""
    n = max(0, n)
    spread = spread or max(1, n // 2)
    base = rng.randint(lo, max(lo, hi - spread))
    return {"nums": [base + rng.randint(0, spread) for _ in range(n)]}
