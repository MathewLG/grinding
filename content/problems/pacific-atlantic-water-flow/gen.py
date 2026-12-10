def generate(rng, n=4, rows=0, cols=0, hi=0, smooth=False, flat=False):
    """A rows × cols height map. smooth=True builds rolling hills ; flat=True is a single plateau (the slow
    case for a search from every cell)."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    hi = hi or max(2, n)
    if flat:  # one big plateau: every cell reaches both oceans
        return {"heights": [[5] * cols for _ in range(rows)]}
    if smooth:
        return {"heights": [[(r * 7 + c * 3) % 11 + (r + c) // 4 for c in range(cols)] for r in range(rows)]}
    return {"heights": [[rng.randint(0, hi) for _ in range(cols)] for _ in range(rows)]}
