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


def generate(rng, n=6, lo=0, hi=9, same=None):
    p = _tree(rng, max(1, n), lo, hi) if not (n <= 7 and rng.random() < 0.08) else []
    q = list(p)
    if same is None:
        same = rng.random() < 0.5
    if not same:
        spots = [i for i, x in enumerate(q) if x is not None]
        if spots and rng.random() < 0.6:
            i = rng.choice(spots)
            q[i] = q[i] + 1 if q[i] < hi else q[i] - 1  # one value differs
        else:
            q.append(rng.randint(lo, hi))  # one extra node: the shapes differ
    return {"p": p, "q": q}
