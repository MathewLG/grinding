def generate(rng, n=6, lo=-50, hi=50, every=1):
    """n addNum calls with a findMedian after every `every` adds (and at the end)."""
    n = max(1, n)
    ops, args = ["MedianFinder"], [[]]
    for i in range(n):
        ops.append("addNum"); args.append([rng.randint(lo, hi)])
        if (i + 1) % every == 0 or i == n - 1:
            ops.append("findMedian"); args.append([])
    return {"ops": ops, "args": args}
