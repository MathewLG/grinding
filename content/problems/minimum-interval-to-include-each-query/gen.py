def generate(rng, n=5, m=0, length=5):
    """n intervals with left ends from 1 to 3n and sizes from 1 to length + 1, and m (default n) queries."""
    n = max(1, n)
    m = m or n
    intervals = []
    for _ in range(n):
        l = rng.randint(1, 3 * n)
        intervals.append([l, l + rng.randint(0, length)])
    return {"intervals": intervals, "queries": [rng.randint(1, 3 * n + length) for _ in range(m)]}
