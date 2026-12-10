def generate(rng, n=8, lo=-5, hi=5, heavy=False):
    """A valid sequence of n operations (pop/top/getMin only when non-empty).
    heavy=True: n/2 pushes, then n/2 getMin calls (worst case for an O(n) getMin)."""
    n = max(1, n)
    ops, args, size = ["MinStack"], [[]], 0
    if heavy:
        for _ in range(n // 2):
            ops.append("push"); args.append([rng.randint(lo, hi)])
        for _ in range(n - n // 2):
            ops.append("getMin"); args.append([])
        return {"ops": ops, "args": args}
    for _ in range(n):
        op = "push" if size == 0 else rng.choice(["push", "push", "pop", "top", "getMin", "getMin"])
        ops.append(op)
        if op == "push":
            args.append([rng.randint(lo, hi)])
            size += 1
        else:
            args.append([])
            size -= op == "pop"
    return {"ops": ops, "args": args}
