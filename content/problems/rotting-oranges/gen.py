def generate(rng, n=4, rows=0, cols=0, empty=0.2, rotten=0.1, corner=False):
    """A rows × cols grid of 0 (empty), 1 (fresh) and 2 (rotten). corner=True: all fresh except one rotten corner
    (the rot needs rows + cols − 2 minutes)."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    if corner:
        grid = [[1] * cols for _ in range(rows)]
        grid[0][0] = 2
        return {"grid": grid}
    grid = []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            x = rng.random()
            row.append(0 if x < empty else 2 if x < empty + rotten else 1)
        grid.append(row)
    return {"grid": grid}
