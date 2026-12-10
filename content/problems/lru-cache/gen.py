def generate(rng, n=8, cap=None, heavy=False):
    """An operation sequence. heavy=True: capacity n/2, fill it, then mix gets and puts over all keys."""
    n = max(1, n)
    if heavy:
        cap = n // 2
        ops, args = ["LRUCache"], [[cap]]
        for k in range(cap):
            ops.append("put"); args.append([k, k])
        for i in range(n):
            k = rng.randrange(cap + cap // 4)
            if rng.random() < 0.5:
                ops.append("get"); args.append([k])
            else:
                ops.append("put"); args.append([k, i])
        return {"ops": ops, "args": args}
    cap = cap or rng.randint(1, 3)
    ops, args = ["LRUCache"], [[cap]]
    used = []  # keys put so far
    while len(ops) < n + 1:
        r = rng.random()
        if r < 0.4 and used:  # read a key we stored (it may have been evicted)
            ops.append("get"); args.append([rng.choice(used)])
        elif r < 0.7 or not used:  # store a brand-new key
            used.append(len(used))
            ops.append("put"); args.append([used[-1], rng.randint(0, 9)])
        elif r < 0.9:  # update a key we stored
            ops.append("put"); args.append([rng.choice(used), rng.randint(0, 9)])
        else:  # a key that was never stored
            ops.append("get"); args.append([len(used) + 5])
    return {"ops": ops, "args": args}
