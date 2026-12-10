def generate(rng, n=4, span=0):
    """n distinct points with coordinates in [-span, span] (default: small, so ties and collinear points happen)."""
    n = max(1, n)
    span = span or max(3, n)
    pts = set()
    while len(pts) < n:
        pts.add((rng.randint(-span, span), rng.randint(-span, span)))
    out = [list(p) for p in pts]
    rng.shuffle(out)
    return {"points": out}
