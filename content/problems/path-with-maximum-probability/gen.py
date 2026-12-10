def generate(rng, n=5, chain=False, extra=-1):
    """n nodes, random undirected edges with probabilities, start and end nodes.
    chain=True: the path 0 - 1 - ... - n-1 (likely edges, listed backwards) plus `extra` unlikely shortcuts."""
    n = max(2, n)
    have, edges, probs = set(), [], []

    def add(a, b, p):
        if a != b and (min(a, b), max(a, b)) not in have:
            have.add((min(a, b), max(a, b)))
            edges.append([a, b])
            probs.append(p)

    if chain:
        for i in range(n - 2, -1, -1):
            add(i + 1, i, 0.999)
        for _ in range(extra if extra >= 0 else 5 * n):
            add(rng.randrange(n), rng.randrange(n), round(rng.uniform(0.0, 0.3), 3))
        return {"n": n, "edges": edges, "succProb": probs, "start_node": 0, "end_node": n - 1}
    for _ in range(extra if extra >= 0 else rng.randint(n - 1, 2 * n)):
        add(rng.randrange(n), rng.randrange(n), rng.choice([0.0, 0.1, 0.2, 0.25, 0.5, 0.5, 0.8, 0.9, 1.0]))
    s, e = rng.sample(range(n), 2)
    return {"n": n, "edges": edges, "succProb": probs, "start_node": s, "end_node": e}
