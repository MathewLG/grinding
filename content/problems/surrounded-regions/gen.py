def generate(rng, n=4, rows=0, cols=0, o=0.5, sealed=False):
    """A rows × cols board of 'X' and 'O'. sealed=True: a ring of 'X' around a block of 'O' (all captured)."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    if sealed:
        return {"board": [["X" if r in (0, rows - 1) or c in (0, cols - 1) else "O" for c in range(cols)] for r in range(rows)]}
    return {"board": [["O" if rng.random() < o else "X" for _ in range(cols)] for _ in range(rows)]}
