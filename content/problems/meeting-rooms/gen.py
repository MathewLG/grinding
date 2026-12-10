def generate(rng, n=4, disjoint=False):
    """n meetings in random order; with disjoint, back-to-back meetings that never clash."""
    n = max(0, n)
    if disjoint:
        out, t = [], 0
        for _ in range(n):
            s = t + rng.randint(0, 2)
            t = s + rng.randint(1, 3)
            out.append([s, t])
        rng.shuffle(out)
        return {"intervals": out}
    out = []
    for _ in range(n):
        s = rng.randint(0, 4 * n)
        out.append([s, s + rng.randint(1, 4)])
    return {"intervals": out}
