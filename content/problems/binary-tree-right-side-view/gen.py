def _level_order(vals, kids, start=0):
    """Write the tree under node `start` (vals[i], kids[i] = [left index, right index]) as a level-order list."""
    out, queue, head = [], [start], 0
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


def _random_tree(rng, n, lo=0, hi=9):
    """n nodes; each new node takes a random free child slot (depth around O(log n))."""
    vals = [rng.randint(lo, hi) for _ in range(n)]
    kids = [[None, None]]
    slots = [(0, 0), (0, 1)]
    for _ in vals[1:]:
        i, side = slots.pop(rng.randrange(len(slots)))
        kids.append([None, None])
        kids[i][side] = len(kids) - 1
        slots += [(len(kids) - 1, 0), (len(kids) - 1, 1)]
    return vals, kids


def generate(rng, n=7, lo=0, hi=9, shape="random"):
    if n <= 7 and rng.random() < 0.08:
        return {"root": []}
    if shape == "complete" or rng.random() < 0.2:
        return {"root": [rng.randint(lo, hi) for _ in range(max(1, n))]}
    return {"root": _level_order(*_random_tree(rng, max(1, n), lo, hi))}
