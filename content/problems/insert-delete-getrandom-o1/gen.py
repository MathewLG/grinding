def generate(rng, n=8, lo=0, hi=4, heavy=False):
    """A valid sequence of n operations (getRandom only when the set is non-empty).
    heavy=True: n distinct inserts then removes, which costs O(n) each for a list-only set."""
    n = max(1, n)
    ops, args = ["RandomizedSet"], [[]]
    if heavy:
        k = n // 2
        for v in range(k):
            ops.append("insert"); args.append([v * 7 - k])
        order = list(range(k))
        rng.shuffle(order)
        for v in order[: n - k]:
            ops.append("remove"); args.append([v * 7 - k])
        return {"ops": ops, "args": args}
    present = set()
    for _ in range(n):
        choices = ["insert", "insert", "remove", "remove"] + (["getRandom"] if present else [])
        op = rng.choice(choices)
        ops.append(op)
        if op == "getRandom":
            args.append([])
            continue
        if op == "remove" and present and rng.random() < 0.7:
            val = rng.choice(sorted(present))
        else:
            val = rng.randint(lo, hi)
        args.append([val])
        if op == "insert":
            present.add(val)
        else:
            present.discard(val)
    return {"ops": ops, "args": args}
