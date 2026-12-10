def generate(rng, n=6, lo=0, hi=None):
    """A BST built by inserting n distinct random values (level-order list)."""
    n = max(2, n)
    hi = hi if hi is not None else max(3 * n, 12)
    vals = rng.sample(range(lo, hi + 1), n)
    nodes = [[vals[0], None, None]]
    for v in vals[1:]:
        cur = nodes[0]
        while True:
            side = 1 if v < cur[0] else 2
            if cur[side] is None:
                cur[side] = [v, None, None]
                break
            cur = cur[side]
    out, queue, head = [], [nodes[0]], 0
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
    return {"root": out}
