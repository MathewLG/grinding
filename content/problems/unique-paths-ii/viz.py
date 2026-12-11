def visualize(v, obstacleGrid):
    rows, cols = len(obstacleGrid), len(obstacleGrid[0])
    v.grid("obstacleGrid", obstacleGrid)
    ways = [0] * cols
    ways[0] = 1
    W = "ways[c] (paths into (r, c))"
    v.dp(W, ways)
    v.step(at="ways[0] = 1", say="Paths only go right or down, so the paths into a cell are those into the cell above plus "
           "those into the cell to its left. Obstacles get 0. Start with 1 way to stand on the start.")
    budget = [70]
    for r, row in enumerate(obstacleGrid):
        for c in range(cols):
            if row[c] == 1:
                ways[c] = 0
                at, say, mark = "ways[c] = 0  # nobody can stand on an obstacle", f"({r}, {c}) is an obstacle: 0 paths go through it.", "miss"
            elif c > 0:
                up = ways[c]
                ways[c] += ways[c - 1]
                at = "ways[c] += ways[c - 1]"
                say = f"({r}, {c}): {up} path(s) from above + {ways[c - 1]} from the left = {ways[c]}."
                mark = "insert"
            else:
                at, say, mark = None, None, None
            if at and budget[0] > 0:
                budget[0] -= 1
                v.step(at=at, say=say, marks={"obstacleGrid": {(r, c): "active"}, W: {c: mark}})
    v.step(at="return ways[-1]", say=f"{ways[-1]} path(s) reach the bottom-right corner.",
           marks={"obstacleGrid": {(rows - 1, cols - 1): "match"}, W: {cols - 1: "match"}})
    return ways[-1]
