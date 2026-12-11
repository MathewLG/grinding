def generate(rng, n=4, rows=0, cols=0, maxh=10, snake=False):
    """A rows × cols grid of heights in 1..maxh.
    snake=True: a winding corridor (even rows, joined at alternating ends) whose steps slowly grow, walled off by
    cells of very different height. Every effort below the answer still lets a search walk far along it."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    if not snake:
        return {"heights": [[rng.randint(1, maxh) for _ in range(cols)] for _ in range(rows)]}
    path = []
    for r in range(0, rows, 2):
        line = [(r, c) for c in range(cols)]
        path += line if (r // 2) % 2 == 0 else line[::-1]
        if r + 2 < rows:
            path.append((r + 1, cols - 1 if (r // 2) % 2 == 0 else 0))
    grid = [[0] * cols for _ in range(rows)]
    h = 1
    for i, (r, c) in enumerate(path):
        h += i // 2 + 1 if i else 0
        grid[r][c] = h
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0:
                above = grid[r - 1][c] if r > 0 else 1
                grid[r][c] = 1_000_000 if above < 500_000 else 1
    return {"heights": grid}
