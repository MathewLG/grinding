def generate(rng, n=6, lo=0, hi=None, calls=None):
    """A BST of n distinct values and a valid sequence of next/hasNext calls (next only while values remain)."""
    n = max(1, n)
    hi = hi if hi is not None else max(3 * n, 12)
    vals = rng.sample(range(lo, hi + 1), n)
    root = [vals[0], None, None]
    for v in vals[1:]:
        cur = root
        while True:
            side = 1 if v < cur[0] else 2
            if cur[side] is None:
                cur[side] = [v, None, None]
                break
            cur = cur[side]
    out, queue, head = [], [root], 0
    while head < len(queue):
        nd = queue[head]
        head += 1
        if nd is None:
            out.append(None)
            continue
        out.append(nd[0])
        queue += [nd[1], nd[2]]
    while out and out[-1] is None:
        out.pop()
    ops, args, left = ["BSTIterator"], [[out]], n
    for _ in range(calls if calls is not None else 2 * n + 1):
        if left and rng.random() < 0.7:
            ops.append("next")
            left -= 1
        else:
            ops.append("hasNext")
        args.append([])
    return {"ops": ops, "args": args}
