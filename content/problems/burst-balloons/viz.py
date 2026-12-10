def visualize(v, nums):
    vals = [1] + nums + [1]
    n = len(vals)
    v.array("vals (1s added at both ends)", vals)
    best = [[0] * n for _ in range(n)]
    shown = [["" if r <= l else 0 for r in range(n)] for l in range(n)]
    G = "best[l][r]: coins from bursting everything strictly between l and r"
    v.grid(G, shown)
    v.step(at="vals = [1] + nums + [1]", say="Pad with 1s so every balloon always has two neighbors. best[l][r] with nothing "
           "between l and r is 0. Fill ranges from shortest to longest.")
    for length in range(2, n):
        for l in range(n - length):
            r = l + length
            cands = {k: best[l][k] + vals[l] * vals[k] * vals[r] + best[k][r] for k in range(l + 1, r)}
            k = max(cands, key=cands.get)
            best[l][r] = cands[k]
            shown[l][r] = best[l][r]
            inner = ", ".join(map(str, vals[l + 1:r]))
            v.step(at="for k in range(l + 1, r):  # k is the LAST", say=f"Between positions {l} and {r} ({inner}): try each "
                   f"balloon as the last one burst. Best is position {k} ({vals[k]}): first clear both sides "
                   f"({best[l][k]} + {best[k][r]}), then burst it next to {vals[l]} and {vals[r]} for "
                   f"{vals[l]}·{vals[k]}·{vals[r]} = {vals[l] * vals[k] * vals[r]}. Total {best[l][r]}.",
                   ranges={"vals (1s added at both ends)": [l, r]},
                   marks={G: {(l, r): "insert", (l, k): "active", (k, r): "active"},
                          "vals (1s added at both ends)": {k: "hit"}})
    v.step(at="return best[0][n - 1]", say=f"Bursting all balloons earns at most {best[0][n - 1]} coins.",
           marks={G: {(0, n - 1): "match"}})
    return best[0][n - 1]
