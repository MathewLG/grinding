def generate(rng, n=6, k=0, m=-1, lo=-10**4, hi=10**4):
    """KthLargest(k, nums) with about n initial values (exactly m if given), then n adds. k ≤ len(nums) + 1."""
    m = rng.randint(0, n) if m < 0 else m
    nums = [rng.randint(lo, hi) for _ in range(m)]
    k = k or rng.randint(1, m + 1)
    ops, args = ["KthLargest"], [[k, nums]]
    for _ in range(max(1, n)):
        ops.append("add")
        args.append([rng.randint(lo, hi)])
    return {"ops": ops, "args": args}
