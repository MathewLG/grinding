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


def generate(rng, n=7, lo=-20, hi=20):
    n = max(1, min(n, hi - lo + 1))
    _, kids = _random_tree(rng, n)
    vals = rng.sample(range(lo, hi + 1), n)  # distinct values
    pre, ino, stack, i = [], [], [], 0
    node = 0
    while stack or node is not None:  # iterative inorder; preorder is recorded when a node is first reached
        while node is not None:
            pre.append(vals[node])
            stack.append(node)
            node = kids[node][0]
        node = stack.pop()
        ino.append(vals[node])
        node = kids[node][1]
    return {"preorder": pre, "inorder": ino}
