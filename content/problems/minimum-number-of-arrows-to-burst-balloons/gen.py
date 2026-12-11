def generate(rng, n=5, span=20, width=6, disjoint=False):
    """n balloons [start, end] inside 0..span with widths up to `width`; disjoint=True lines them up without overlap."""
    n = max(1, n)
    if disjoint:
        pts = [[3 * i, 3 * i + 1] for i in range(n)]
        rng.shuffle(pts)
        return {"points": pts}
    pts = []
    for _ in range(n):
        a = rng.randint(0, span)
        pts.append([a, a + rng.randint(0, width)])
    return {"points": pts}
