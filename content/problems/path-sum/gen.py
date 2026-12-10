def _tree(rng, n, lo=0, hi=9, distinct=False):
    """A random binary tree with n nodes as a level-order list (None for gaps). Each new node takes a random free
    child slot, which gives varied shapes with depth around O(log n)."""
    if n <= 0:
        return []
    vals = rng.sample(range(lo, hi + 1), n) if distinct else [rng.randint(lo, hi) for _ in range(n)]
    kids = [[None, None]]
    slots = [(0, 0), (0, 1)]
    for _ in vals[1:]:
        i, side = slots.pop(rng.randrange(len(slots)))
        kids.append([None, None])
        kids[i][side] = len(kids) - 1
        slots += [(len(kids) - 1, 0), (len(kids) - 1, 1)]
    out, queue, head = [], [0], 0
    while head < len(queue):
        i = queue[head]
        head += 1
        if i is None:
            out.append(None)
            continue
        out.append(vals[i])
        queue += kids[i]
    while out and out[-1] is None:
        out.pop()
    return out


def generate(rng, n=6, lo=-3, hi=5, hit=None):
    """A random tree and a target that matches some root-to-leaf path (or, sometimes, a partial path)."""
    if n <= 3 and rng.random() < 0.1:
        return {"root": [], "targetSum": rng.choice([0, 1])}
    vals = _tree(rng, max(1, n), lo, hi)
    # rebuild children to find paths
    nodes = [None if x is None else [x, None, None] for x in vals]
    kids = iter(range(1, len(nodes)))
    for i, nd in enumerate(nodes):
        if nd is None:
            continue
        nd[1] = next(kids, None)
        nd[2] = next(kids, None)
    sums, stack = [], [(0, nodes[0][0], False)]
    while stack:
        i, s, _ = stack.pop()
        nd = nodes[i]
        l = nd[1] if nd[1] is not None and nodes[nd[1]] is not None else None
        r = nd[2] if nd[2] is not None and nodes[nd[2]] is not None else None
        sums.append((s, l is None and r is None))
        for c in (l, r):
            if c is not None:
                stack.append((c, s + nodes[c][0], False))
    if hit is None:
        hit = rng.random()
    leaf_sums = [s for s, leaf in sums if leaf]
    inner_sums = [s for s, leaf in sums if not leaf]
    if hit < 0.5:
        target = rng.choice(leaf_sums)
    elif hit < 0.8 and inner_sums:
        target = rng.choice(inner_sums)
    else:
        target = rng.randint(lo * 3, hi * 3)
    return {"root": vals, "targetSum": target}
