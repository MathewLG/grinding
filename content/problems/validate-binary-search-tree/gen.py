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


def _bst(rng, n, lo=0, hi=99):
    """A binary search tree of n distinct values from lo..hi, inserted in random order (depth around O(log n))."""
    vals = rng.sample(range(lo, hi + 1), n)
    kids = [[None, None] for _ in vals]
    for i in range(1, n):
        j = 0
        while True:
            side = 0 if vals[i] < vals[j] else 1
            if kids[j][side] is None:
                kids[j][side] = i
                break
            j = kids[j][side]
    return vals, kids


def generate(rng, n=7, lo=0, hi=20):
    n = max(1, min(n, hi - lo + 1))
    vals, kids = _bst(rng, n, lo, hi)
    r = rng.random()
    if r < 0.25 and n > 1:  # break it far from where the break happens: swap two values
        i, j = rng.sample(range(n), 2)
        vals[i], vals[j] = vals[j], vals[i]
    elif r < 0.4 and n > 1:  # a duplicate value
        i, j = rng.sample(range(n), 2)
        vals[i] = vals[j]
    return {"root": _level_order(vals, kids)}
