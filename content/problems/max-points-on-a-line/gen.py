def generate(rng, n=6, span=None):
    """n distinct points with coordinates in -span..span (span defaults to a small grid, so many points line up)."""
    n = max(1, n)
    span = span if span is not None else max(2, int((n ** 0.5) / 2) + 1)
    cells = [[x, y] for x in range(-span, span + 1) for y in range(-span, span + 1)]
    return {"points": rng.sample(cells, min(n, len(cells)))}
