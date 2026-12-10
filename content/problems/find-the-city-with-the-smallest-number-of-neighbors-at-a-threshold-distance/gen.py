def generate(rng, n=4, extra=-1, maxw=6):
    """n cities, random undirected weighted roads (no repeats), and a threshold."""
    n = max(2, n)
    have, edges = set(), []
    for _ in range(extra if extra >= 0 else rng.randint(1, 2 * n)):
        a, b = rng.sample(range(n), 2)
        if (min(a, b), max(a, b)) not in have:
            have.add((min(a, b), max(a, b)))
            edges.append([a, b, rng.randint(1, maxw)])
    return {"n": n, "edges": edges, "distanceThreshold": rng.randint(1, 2 * maxw)}
