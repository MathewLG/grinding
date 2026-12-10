def generate(rng, n=4, edges=0, cycle=-1.0, chain=False):
    """numCourses = n and random prerequisites [a, b] ('take b before a'). With probability `cycle` (default 0.4)
    one edge closes a cycle. chain=True: a single chain n-1 → ... → 0 listed in reverse (worst case for rescans)."""
    n = max(1, n)
    if chain:
        return {"numCourses": n, "prerequisites": [[i, i + 1] for i in range(n - 1)]}
    order = list(range(n))
    rng.shuffle(order)
    pos = {c: i for i, c in enumerate(order)}
    m = edges or rng.randint(0, n + 1)
    pairs = set()
    for _ in range(m):
        if n < 2:
            break
        x, y = rng.sample(range(n), 2)
        b, a = (x, y) if pos[x] < pos[y] else (y, x)  # b comes earlier: a valid prerequisite
        pairs.add((a, b))
    if n >= 2 and rng.random() < (0.4 if cycle < 0 else cycle):
        x, y = rng.sample(range(n), 2)
        pairs.add((x, y))
        pairs.add((y, x)) if rng.random() < 0.5 else None
    return {"numCourses": n, "prerequisites": [list(p) for p in sorted(pairs)]}
