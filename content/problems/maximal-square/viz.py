def visualize(v, matrix):
    rows, cols = len(matrix), len(matrix[0])
    v.grid("matrix", matrix)
    side = [0] * (cols + 1)
    S = "side[c + 1] (biggest square ending here)"
    v.dp(S, side)
    best = 0
    v.step(at="side = [0] * (cols + 1)", say="For each cell, ask: what's the biggest all-1 square whose bottom-right corner is "
           "here? It's 1 more than the smallest of the answers above, to the left and up-left, because all three squares "
           "must fit. The extra slot side[0] is a 0 border for column 0.")
    budget = [70]
    for r, row in enumerate(matrix):
        diag = 0
        for c in range(cols):
            up = side[c + 1]
            left = side[c]
            if row[c] == "1":
                side[c + 1] = 1 + min(up, left, diag)
                best = max(best, side[c + 1])
                k = side[c + 1]
                if budget[0] > 0:
                    budget[0] -= 1
                    v.step(at="side[c + 1] = 1 + min(up, side[c], diag)", say=f"({r}, {c}) is 1: above {up}, left {left}, "
                           f"up-left {diag}. The smallest is {min(up, left, diag)}, so a {k} × {k} square ends here. Best side: {best}.",
                           marks={"matrix": {(i, j): "hit" for i in range(r - k + 1, r + 1) for j in range(c - k + 1, c + 1)}, S: {c + 1: "insert"}},
                           vars={"best": best})
            else:
                side[c + 1] = 0
                if budget[0] > 0:
                    budget[0] -= 1
                    v.step(at="side[c + 1] = 0  # a 0", say=f"({r}, {c}) is 0: no square can end here.",
                           marks={"matrix": {(r, c): "miss"}, S: {c + 1: "miss"}}, vars={"best": best})
            diag = up
    v.step(at="return best * best", say=f"The biggest square has side {best}, so its area is {best * best}.", vars={"best": best})
    return best * best
