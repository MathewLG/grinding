def generate(rng, n=5):
    """n sorted, disjoint intervals with small gaps, and a new interval somewhere among them."""
    intervals, pos = [], -1
    for _ in range(max(0, n)):
        s = pos + rng.randint(1, 3)
        e = s + rng.randint(0, 3)
        intervals.append([s, e])
        pos = e
    a = rng.randint(0, pos + 2)
    b = a + rng.randint(0, 4)
    return {"intervals": intervals, "newInterval": [a, b]}
