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


def _levels(vals):
    """Level-order list → nested (val, left, right) tuples."""
    if not vals:
        return None
    nodes = [None if v is None else [v, None, None] for v in vals]
    kids = iter(nodes[1:])
    for nd in nodes:
        if nd is None:
            continue
        nd[1] = next(kids, None)
        nd[2] = next(kids, None)
    return nodes[0]


def _flat(root):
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
    return out


def _mirror(nd):
    return None if nd is None else [nd[0], _mirror(nd[2]), _mirror(nd[1])]


def generate(rng, n=6, lo=0, hi=5, symmetric=None):
    """A tree whose two halves are mirror images (maybe with one change), or a random tree."""
    if symmetric is None:
        symmetric = rng.random() < 0.6
    half = _levels(_tree(rng, max(0, (n - 1) // 2), lo, hi))
    root = [rng.randint(lo, hi), half, _mirror(half)]
    if not symmetric:
        r = rng.random()
        if r < 0.4 and half is not None:
            root[2] = _mirror(half)
            node = root[2]
            node[0] = node[0] + 1 if node[0] < hi else node[0] - 1  # one value differs
        elif r < 0.7:
            root[2] = half  # same, not mirrored
        else:
            return {"root": _tree(rng, max(1, n), lo, hi)}
    return {"root": _flat(root)}
