def generate(rng, n=6, keys=2, heavy=False):
    """A valid operation sequence: set() timestamps strictly increase; get() asks about any time.
    heavy=True: n/2 sets on one key, then n/2 gets (worst case for a linear scan in get)."""
    n = max(1, n)
    names = ["a", "b", "c", "d"][:max(1, keys)]
    ops, args, t = ["TimeMap"], [[]], 0
    if heavy:
        for i in range(n // 2):
            t += rng.randint(1, 3)
            ops.append("set"); args.append(["k", f"v{i}", t])
        for _ in range(n - n // 2):
            ops.append("get"); args.append(["k", rng.randint(0, t + 2)])
        return {"ops": ops, "args": args}
    count = 0
    for _ in range(n):
        if rng.random() < 0.55:
            t += rng.randint(1, 3)
            count += 1
            ops.append("set"); args.append([rng.choice(names), f"v{count}", t])
        else:
            ops.append("get"); args.append([rng.choice(names + ["z"]), rng.randint(0, t + 2)])
    return {"ops": ops, "args": args}
