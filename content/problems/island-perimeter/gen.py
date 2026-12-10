def generate(rng, n=4, rows=0, cols=0, fill=0.5):
    """A rows × cols grid holding exactly one island (4-connected land) with no lakes inside."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    grid = [[0] * cols for _ in range(rows)]
    start = (rng.randrange(rows), rng.randrange(cols))
    grid[start[0]][start[1]] = 1
    land, frontier = [start], [start]
    target = max(1, int(rows * cols * fill))
    while len(land) < target and frontier:  # grow the island one random neighbour at a time
        r, c = frontier[rng.randrange(len(frontier))]
        options = [(a, b) for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
                   if 0 <= a < rows and 0 <= b < cols and grid[a][b] == 0]
        if not options:
            frontier.remove((r, c))
            continue
        a, b = rng.choice(options)
        grid[a][b] = 1
        land.append((a, b))
        frontier.append((a, b))
    outside = [(r, c) for r in range(rows) for c in range(cols)
               if grid[r][c] == 0 and (r in (0, rows - 1) or c in (0, cols - 1))]
    seen = set(outside)
    while outside:  # water reachable from the border is sea; anything else is a lake: fill it
        r, c = outside.pop()
        for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= a < rows and 0 <= b < cols and grid[a][b] == 0 and (a, b) not in seen:
                seen.add((a, b))
                outside.append((a, b))
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0 and (r, c) not in seen:
                grid[r][c] = 1
    return {"grid": grid}
