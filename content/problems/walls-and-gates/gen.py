INF = 2147483647


def generate(rng, n=4, rows=0, cols=0, wall=0.2, gate=0.1):
    """A rows × cols grid of walls (-1), gates (0) and empty rooms (INF), with at least one gate."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    grid = []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            x = rng.random()
            row.append(0 if x < gate else -1 if x < gate + wall else INF)
        grid.append(row)
    if not any(0 in row for row in grid):
        grid[rng.randrange(rows)][rng.randrange(cols)] = 0
    return {"rooms": grid}
