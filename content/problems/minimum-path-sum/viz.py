def visualize(v, grid):
    rows, cols = len(grid), len(grid[0])
    v.grid("grid", grid)
    best = [0] * cols
    B = "best[c] (cheapest path to (r, c))"
    v.dp(B, best)
    v.step(at="best = [0] * cols", say="Every path only moves right or down, so the cheapest way into a cell comes from the cell "
           "above or the cell to its left. Fill row by row, keeping one row of best costs.")
    budget = [70]
    for r in range(rows):
        for c in range(cols):
            if r == 0 and c == 0:
                best[c] = grid[0][0]
                why, src, at = f"The start costs {grid[0][0]}.", None, "best[c] = grid[0][0]"
            elif r == 0:
                best[c] = best[c - 1] + grid[r][c]
                why, src, at = f"Top row: only reachable from the left, {best[c] - grid[r][c]} + {grid[r][c]} = {best[c]}.", (r, c - 1), "best[c] = best[c - 1] + grid[r][c]  # top row"
            elif c == 0:
                up = best[c]
                best[c] = up + grid[r][c]
                why, src, at = f"Left column: only reachable from above, {up} + {grid[r][c]} = {best[c]}.", (r - 1, c), "best[c] = best[c] + grid[r][c]  # left column"
            else:
                up, left = best[c], best[c - 1]
                best[c] = min(up, left) + grid[r][c]
                src = (r - 1, c) if up <= left else (r, c - 1)
                why = f"From above costs {up}, from the left {left}: take {min(up, left)}, plus {grid[r][c]} = {best[c]}."
                at = "best[c] = min(best[c], best[c - 1]) + grid[r][c]"
            if budget[0] > 0:
                budget[0] -= 1
                m = {(r, c): "active"}
                if src:
                    m[src] = "hit"
                v.step(at=at, say=f"({r}, {c}): {why}", marks={"grid": m, B: {c: "insert"}})
    v.step(at="return best[-1]", say=f"The cheapest path to the bottom-right costs {best[-1]}.",
           marks={"grid": {(rows - 1, cols - 1): "match"}, B: {cols - 1: "match"}})
    return best[-1]
