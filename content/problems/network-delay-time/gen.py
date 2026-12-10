def generate(rng, n=4, chain=False, extra=-1, maxw=9):
    """n nodes, a random set of directed weighted edges (no self-loops, no repeated (u, v)), and a start k.
    chain=True: the path 1 → 2 → ... → n listed backwards plus `extra` heavy random edges (Bellman-Ford needs n rounds)."""
    n = max(1, n)
    if chain:
        times = [[i, i + 1, 1] for i in range(n - 1, 0, -1)]
        have = {(u, v) for u, v, _ in times}
        for _ in range(extra if extra >= 0 else 5 * n):
            u, v = rng.randrange(1, n + 1), rng.randrange(1, n + 1)
            if u != v and (u, v) not in have:
                have.add((u, v))
                times.append([u, v, rng.randint(n, 2 * n)])
        return {"times": times, "n": n, "k": 1}
    m = extra if extra >= 0 else rng.randint(n - 1, 2 * n + 1)
    have, times = set(), []
    for _ in range(m):
        if n < 2:
            break
        u, v = rng.sample(range(1, n + 1), 2)
        if (u, v) not in have:
            have.add((u, v))
            times.append([u, v, rng.randint(0 if rng.random() < 0.1 else 1, maxw)])
    return {"times": times, "n": n, "k": rng.randint(1, n)}
