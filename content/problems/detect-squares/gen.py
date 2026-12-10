def generate(rng, n=8, k=3, heavy=False):
    """n operations on points with coordinates 0..k; heavy: n adds, then n / 4 counts."""
    n = max(1, n)
    ops, args = ["DetectSquares"], [[]]

    def pt():
        return [rng.randint(0, k), rng.randint(0, k)]

    if heavy:
        for _ in range(n):
            ops.append("add"); args.append([pt()])
        for _ in range(max(1, n // 4)):
            ops.append("count"); args.append([pt()])
        return {"ops": ops, "args": args}
    for _ in range(n):
        op = rng.choice(["add", "add", "count"])
        ops.append(op)
        args.append([pt()])
    return {"ops": ops, "args": args}
