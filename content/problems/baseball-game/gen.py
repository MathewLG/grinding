def generate(rng, n=6, lo=-9, hi=9):
    """A valid record: + needs two scores, D and C need one."""
    n = max(1, n)
    ops, size = [], 0
    for _ in range(n):
        choices = ["num", "num"] + (["D", "C"] if size >= 1 else []) + (["+", "+"] if size >= 2 else [])
        op = rng.choice(choices)
        if op == "num":
            ops.append(str(rng.randint(lo, hi)))
            size += 1
        else:
            ops.append(op)
            size += -1 if op == "C" else 1
    return {"operations": ops}
