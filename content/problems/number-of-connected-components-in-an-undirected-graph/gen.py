def generate(rng, n=4, chain=False, edges=-1):
    """n nodes and random distinct undirected edges (default count 0..n). chain=True: the path 0-1-...-(n-1) listed
    from the far end, the worst case for label spreading."""
    n = max(1, n)
    if chain:
        return {"n": n, "edges": [[i, i + 1] for i in reversed(range(n - 1))]}
    m = edges if edges >= 0 else rng.randint(0, n)
    pairs = set()
    for _ in range(m):
        if n < 2:
            break
        a, b = rng.sample(range(n), 2)
        if (b, a) not in pairs:
            pairs.add((a, b))
    out = [list(p) for p in pairs]
    rng.shuffle(out)
    return {"n": n, "edges": out}
