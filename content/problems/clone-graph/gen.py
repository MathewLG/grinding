def generate(rng, n=4, extra=1.0):
    """A connected undirected graph on nodes 1..n (a random tree plus about extra · n more edges), as adjacency lists.
    n = 0 gives the empty graph."""
    if n <= 0:
        return {"node": []}
    edges = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        edges.add((u, v))
    for _ in range(int(extra * n)):
        a, b = rng.sample(range(1, n + 1), 2) if n > 1 else (1, 1)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    adj = [[] for _ in range(n)]
    for a, b in sorted(edges):
        adj[a - 1].append(b)
        adj[b - 1].append(a)
    for nbrs in adj:
        rng.shuffle(nbrs)
    return {"node": adj}
