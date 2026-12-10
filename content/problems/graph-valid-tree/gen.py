def generate(rng, n=4, chain=False, extra=-1.0, drop=-1.0):
    """A random tree on n nodes (node i > 0 joins a random earlier node), then maybe one extra edge (a cycle) and/or
    one dropped edge (disconnected). chain=True: the path 0-1-...-(n-1), edges listed from the far end."""
    n = max(1, n)
    if chain:
        return {"n": n, "edges": [[i, i + 1] for i in reversed(range(n - 1))]}
    labels = list(range(n))
    rng.shuffle(labels)
    edges = [[labels[i], labels[rng.randrange(i)]] for i in range(1, n)]
    if n >= 3 and rng.random() < (0.35 if extra < 0 else extra):
        a, b = rng.sample(range(n), 2)
        if [a, b] not in edges and [b, a] not in edges:
            edges.append([a, b])
    if edges and rng.random() < (0.35 if drop < 0 else drop):
        edges.pop(rng.randrange(len(edges)))
    for e in edges:
        if rng.random() < 0.5:
            e.reverse()
    rng.shuffle(edges)
    return {"n": n, "edges": edges}
