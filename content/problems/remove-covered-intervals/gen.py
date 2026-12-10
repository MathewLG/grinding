def generate(rng, n=5, span=12, disjoint=False):
    """n distinct intervals [a, b] with a < b inside 0..span; disjoint=True gives non-overlapping ones."""
    n = max(1, n)
    if disjoint:
        ivs = [[2 * i, 2 * i + 1] for i in range(n)]
        rng.shuffle(ivs)
        return {"intervals": ivs}
    seen, ivs = set(), []
    tries = 0
    while len(ivs) < n and tries < 50 * n:
        tries += 1
        a = rng.randint(0, span - 1)
        b = rng.randint(a + 1, span)
        if (a, b) not in seen:
            seen.add((a, b))
            ivs.append([a, b])
    return {"intervals": ivs}
