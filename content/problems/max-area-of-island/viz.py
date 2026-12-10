def visualize(v, grid):
    grid = [row[:] for row in grid]
    v.grid("grid", grid)
    rows, cols = len(grid), len(grid[0])
    seen = set()
    best = 0
    budget = [120]

    def step(at, say, extra=None, size=0):
        if budget[0] > 0:
            budget[0] -= 1
            m = {cell: "done" for cell in seen}
            m.update(extra or {})
            v.step(at=at, say=say, marks={"grid": m}, vars={"size": size, "best": best})

    v.step(at="best = 0", say="Scan the grid. Each time we meet unvisited land, flood its island, counting cells as they're "
           "marked, and keep the largest count.", vars={"best": 0})
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != 1:
                continue
            grid[r][c] = 0
            seen.add((r, c))
            size = 1
            step("size = 1  # the starting cell", f"New island at ({r}, {c}). It has 1 cell so far.", {(r, c): "hit"}, size)
            stack = [(r, c)]
            while stack:
                a, b = stack.pop()
                for na, nb in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= na < rows and 0 <= nb < cols and grid[na][nb] == 1:
                        grid[na][nb] = 0
                        seen.add((na, nb))
                        size += 1
                        stack.append((na, nb))
                        step("size += 1", f"({na}, {nb}) joins the island: {size} cells.", {(na, nb): "push", (a, b): "active"}, size)
            old = best
            best = max(best, size)
            step("best = max(best, area(r, c))", f"This island has {size} cells. " +
                 (f"That beats the previous best ({old})." if size > old else f"The best stays {best}."), None, size)
    v.step(at="return best", say=f"The largest island has {best} cell(s).", vars={"best": best})
    return best
