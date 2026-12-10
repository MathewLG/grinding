def visualize(v, grid):
    grid = [row[:] for row in grid]
    v.grid("grid", grid)
    rows, cols = len(grid), len(grid[0])
    island = {}  # cell -> island number, for colouring
    count = 0
    budget = [120]

    def marks(extra=None):
        m = {cell: "done" for cell in island}
        m.update(extra or {})
        return {"grid": m}

    def step(at, say, extra=None):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at=at, say=say, marks=marks(extra), vars={"count": count})

    v.step(at="count = 0", say="Scan the grid in reading order. The first time we meet land that isn't part of an island we've "
           "already seen, it starts a new island; then erase that whole island so we never count it again.",
           vars={"count": 0})
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1":
                continue
            count += 1
            grid[r][c] = "0"
            island[(r, c)] = count
            step("count += 1  # land that no earlier island", f"({r}, {c}) is land no earlier island reached: island #{count}. "
                 "Now flood it with a stack, turning each cell to water as it's pushed.", {(r, c): "hit"})
            stack = [(r, c)]
            while stack:
                a, b = stack.pop()
                for na, nb in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= na < rows and 0 <= nb < cols and grid[na][nb] == "1":
                        grid[na][nb] = "0"
                        island[(na, nb)] = count
                        stack.append((na, nb))
                        step("grid[nr][nc] = \"0\"  # mark when pushing", f"({na}, {nb}) touches ({a}, {b}): same island. "
                             "Mark it as water now, so it's pushed only once.", {(na, nb): "push", (a, b): "active"})
            step("                    sink(r, c)", f"Island #{count} is fully erased ({sum(1 for x in island.values() if x == count)} cells). Keep scanning.")
    v.step(at="return count", say=f"The scan is done: {count} island(s).", marks=marks(), vars={"count": count})
    return count
