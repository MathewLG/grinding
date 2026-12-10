def _level_order(vals, kids):
    """Write a tree given by vals[i] and kids[i] = [left index, right index] as a level-order list."""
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


def _tree(rng, n, lo=0, hi=9):
    """A random binary tree with n nodes: each new node takes a random free child slot (depth around O(log n))."""
    vals = [rng.randint(lo, hi) for _ in range(n)]
    kids = [[None, None]]
    slots = [(0, 0), (0, 1)]
    for _ in vals[1:]:
        i, side = slots.pop(rng.randrange(len(slots)))
        kids.append([None, None])
        kids[i][side] = len(kids) - 1
        slots += [(len(kids) - 1, 0), (len(kids) - 1, 1)]
    return _level_order(vals, kids)


def _caterpillar(rng, n, lo=0, hi=9):
    """A spine of n // 2 nodes going down one random side, each with one leaf on the other side: height about n / 2."""
    spine = max(1, n // 2)
    vals = [rng.randint(lo, hi) for _ in range(2 * spine)]
    kids = [[None, None] for _ in vals]
    for i in range(spine - 1):
        side = rng.randrange(2)
        kids[i][side] = i + 1
        kids[i][1 - side] = spine + i
    return _level_order(vals, kids)


def generate(rng, n=6, lo=0, hi=9, shape="random"):
    if shape == "caterpillar":
        return {"root": _caterpillar(rng, n, lo, hi)}
    if n <= 7 and rng.random() < 0.08:
        return {"root": []}
    return {"root": _tree(rng, max(1, n), lo, hi)}
