def generate(rng, n=6, lo=0, hi=9, perf=False):
    """Two sorted lists with n values in total; sometimes one is empty. perf=True: interleaved values, worst case
    for inserting one list into the other."""
    n = max(0, n)
    if perf:
        return {"list1": list(range(0, 2 * (n // 2), 2)), "list2": list(range(1, 2 * (n - n // 2), 2))}
    k = rng.randint(0, n) if rng.random() < 0.8 else rng.choice([0, n])
    vals = [rng.randint(lo, hi) for _ in range(n)]
    return {"list1": sorted(vals[:k]), "list2": sorted(vals[k:])}
