def visualize(v, triangle):
    n = len(triangle)
    T = "triangle"
    shown = [[triangle[r][j] if j <= r else "" for j in range(n)] for r in range(n)]
    v.dp(T, shown)
    best = triangle[-1][:]
    B = "best[j] (cheapest path down from the current row)"
    v.dp(B, best)
    v.step(at="best = triangle[-1][:]", say="Work from the bottom up. From a cell in the last row, the path is just that cell, so "
           "best starts as the last row.", marks={T: {(n - 1, j): "done" for j in range(n)}})
    budget = [60]
    for r in range(n - 2, -1, -1):
        for j in range(r + 1):
            down, diag = best[j], best[j + 1]
            best[j] = triangle[r][j] + min(down, diag)
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at="best[j] = triangle[r][j] + min(best[j], best[j + 1])",
                       say=f"Row {r}, position {j} (value {triangle[r][j]}): below it the paths cost {down} and {diag}; take "
                       f"{min(down, diag)}. Cheapest path from here: {triangle[r][j]} + {min(down, diag)} = {best[j]}.",
                       marks={T: {(r, j): "active", (r + 1, j if down <= diag else j + 1): "hit"}, B: {j: "insert"}})
    v.step(at="return best[0]", say=f"best[0] is the cheapest path from the top: {best[0]}.", marks={B: {0: "match"}, T: {(0, 0): "match"}})
    return best[0]
