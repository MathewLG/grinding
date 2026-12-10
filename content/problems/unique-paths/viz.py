def visualize(v, m, n):
    table = [[1] * n] + [[""] * n for _ in range(m - 1)]
    G = "paths to each cell"
    v.dp(G, table)
    row = [1] * n
    v.step(at="row = [1] * n", say=f"A {m} × {n} grid. Every cell of the top row is reached one way: keep going right. "
           f"Only one row needs to be kept in memory; the table shows all of them.", marks={G: {(0, c): "insert" for c in range(n)}})
    for r in range(1, m):
        table[r][0] = 1
        for c in range(1, n):
            above, left = row[c], row[c - 1]
            row[c] += row[c - 1]
            table[r][c] = row[c]
            if m * n <= 30 or c == n - 1:
                v.step(at="row[c] += row[c - 1]", say=f"Cell ({r}, {c}): every path arrives from above ({above}) or from "
                       f"the left ({left}): {row[c]}.", marks={G: {(r, c): "insert"}},
                       deps={G: {(r, c): [(r - 1, c), (r, c - 1)]}})
    v.step(at="return row[-1]", say=f"{row[-1]} different paths reach the bottom-right corner.", marks={G: {(m - 1, n - 1): "match"}})
    return row[-1]
