def _level_order(vals, kids, start=0):
    """Write the subtree under node `start` (vals[i], kids[i] = [left index, right index]) as a level-order list."""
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


def _random_tree(rng, n, lo, hi):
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


def generate(rng, n=6, lo=0, hi=3, m=3):
    vals, kids = _random_tree(rng, max(1, n), lo, hi)
    root = [] if n <= 7 and rng.random() < 0.05 else _level_order(vals, kids)
    if root and rng.random() < 0.6:
        sub = _level_order(vals, kids, rng.randrange(len(vals)))  # a real subtree: the answer is True
        if rng.random() < 0.3 and len(sub) > 1:
            sub = sub[:-1]  # drop its last node: the top part still matches, but not the whole subtree
            while sub and sub[-1] is None:
                sub.pop()
    else:
        sub = _level_order(*_random_tree(rng, rng.randint(1, max(1, m)), lo, hi))
    return {"root": root, "subRoot": sub}
