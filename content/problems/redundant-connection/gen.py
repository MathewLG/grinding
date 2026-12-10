def generate(rng, n=4, chain=False):
    """A random tree on nodes 1..n plus one extra edge, in random order. chain=True: a triangle 1-2-3 first, then
    the path 3-4-...-n, so the answer is the third edge (worst case for removing edges from the end)."""
    n = max(3, n)
    if chain:
        return {"edges": [[1, 2], [2, 3], [1, 3]] + [[i, i + 1] for i in range(3, n)]}
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    edges = [sorted([labels[i], labels[rng.randrange(i)]]) for i in range(1, n)]
    have = {tuple(e) for e in edges}
    while True:
        a, b = sorted(rng.sample(range(1, n + 1), 2))
        if (a, b) not in have:
            edges.append([a, b])
            break
    rng.shuffle(edges)
    return {"edges": edges}
