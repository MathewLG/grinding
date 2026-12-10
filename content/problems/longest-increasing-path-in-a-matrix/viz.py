def visualize(v, matrix):
    rows, cols = len(matrix), len(matrix[0])
    v.grid("matrix", matrix)
    longest = [[1] * cols for _ in range(rows)]
    shown = [["·"] * cols for _ in range(rows)]
    L = "longest path starting at each cell"
    v.grid(L, shown)
    cells = sorted(((matrix[r][c], r, c) for r in range(rows) for c in range(cols)), reverse=True)
    v.step(at="cells = sorted(", say="A path from a cell only moves to larger neighbors. So if cells are finished from the "
           "largest value down, every neighbor a path could continue into is already final.")
    for val, r, c in cells:
        ups = []
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] > val:
                longest[r][c] = max(longest[r][c], longest[nr][nc] + 1)
                ups.append((nr, nc))
        shown[r][c] = longest[r][c]
        say = (f"Cell ({r}, {c}) = {val}. " + (
            "No larger neighbor: a path from here has length 1." if not ups else
            "Larger neighbors " + ", ".join(f"{matrix[a][b]} (path {longest[a][b]})" for a, b in ups)
            + f": continue into the best one, 1 + {longest[r][c] - 1} = {longest[r][c]}."))
        v.step(at="longest[r][c] = max(longest[r][c], longest[nr][nc] + 1)", say=say,
               marks={"matrix": {(r, c): "active", **{p: "hit" for p in ups}}, L: {(r, c): "insert"}})
    best = max(max(row) for row in longest)
    v.step(at="return max(max(row) for row in longest)", say=f"The longest increasing path has {best} cells.",
           marks={L: {(r, c): "match" for r in range(rows) for c in range(cols) if longest[r][c] == best}})
    return best
