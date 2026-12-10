def generate(rng, n=4, complete=False, k=-1):
    """n cities, random flights (no self-loops, no repeated pair), src != dst and a stop limit k.
    complete=True: every pair has a flight except into dst, so no route exists and every route must be ruled out."""
    n = max(2, n)
    if complete:
        flights = [[a, b, rng.randint(1, 100)] for a in range(n) for b in range(n) if a != b and b != n - 1]
        return {"n": n, "flights": flights, "src": 0, "dst": n - 1, "k": k if k >= 0 else n // 2}
    have, flights = set(), []
    for _ in range(rng.randint(1, 2 * n)):
        a, b = rng.sample(range(n), 2)
        if (a, b) not in have:
            have.add((a, b))
            flights.append([a, b, rng.randint(1, 9)])
    src, dst = rng.sample(range(n), 2)
    return {"n": n, "flights": flights, "src": src, "dst": dst, "k": k if k >= 0 else rng.randint(0, n - 1)}
