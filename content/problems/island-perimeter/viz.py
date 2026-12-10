def visualize(v, grid):
    v.grid("grid", grid)
    rows, cols = len(grid), len(grid[0])
    perimeter = 0
    seen = []
    budget = [120]

    def step(at, say, extra):
        if budget[0] > 0:
            budget[0] -= 1
            m = {cell: "done" for cell in seen}
            m.update(extra)
            v.step(at=at, say=say, marks={"grid": m}, vars={"perimeter": perimeter})

    v.step(at="perimeter = 0", say="Every land cell brings 4 edges. An edge between two land cells is inside the island, "
           "so it must not count for either of them: subtract 2 for each such shared edge.", vars={"perimeter": 0})
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0:
                continue
            perimeter += 4
            seen.append((r, c))
            step("perimeter += 4", f"({r}, {c}) is land: +4, perimeter = {perimeter}.", {(r, c): "active"})
            if r > 0 and grid[r - 1][c] == 1:
                perimeter -= 2
                step("perimeter -= 2  # shared with the cell above", f"({r - 1}, {c}) above is land too. The edge between them "
                     f"was counted by both cells: −2, perimeter = {perimeter}.", {(r, c): "active", (r - 1, c): "match"})
            if c > 0 and grid[r][c - 1] == 1:
                perimeter -= 2
                step("perimeter -= 2  # shared with the cell to the left", f"({r}, {c - 1}) on the left is land too: −2, "
                     f"perimeter = {perimeter}.", {(r, c): "active", (r, c - 1): "match"})
    v.step(at="return perimeter", say=f"Each shared edge was removed once, when its lower or right cell was visited. "
           f"Perimeter: {perimeter}.", marks={"grid": {cell: "done" for cell in seen}}, vars={"perimeter": perimeter})
    return perimeter
