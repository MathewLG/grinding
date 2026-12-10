def visualize(v, strs, m, n):
    best = [[0] * (n + 1) for _ in range(m + 1)]
    B = "best[z][o] (most strings within z zeros, o ones)"
    v.dp(B, best, rows=[f"z={z}" for z in range(m + 1)], cols=[f"o={o}" for o in range(n + 1)])
    v.array("strs", strs)
    v.step(at="best = [[0] * (n + 1) for _ in range(m + 1)]", say=f"A knapsack with two capacities: {m} zeros and {n} ones. "
           "Each string is taken at most once. best[z][o] is the most strings that fit within z zeros and o ones so far.")
    for i, s in enumerate(strs):
        zeros, ones = s.count("0"), s.count("1")
        changed = {}
        for z in range(m, zeros - 1, -1):
            for o in range(n, ones - 1, -1):
                if best[z - zeros][o - ones] + 1 > best[z][o]:
                    best[z][o] = best[z - zeros][o - ones] + 1
                    changed[(z, o)] = "insert"
        v.step(at="best[z][o] = max(best[z][o], best[z - zeros][o - ones] + 1)",
               say=f'"{s}" costs {zeros} zero(s) and {ones} one(s). For every budget (z, o), going from large to small so "{s}" '
               f"is counted once: take it on top of best[z − {zeros}][o − {ones}], or skip it. {len(changed)} cell(s) improved.",
               pointers={"strs": {"s": i}}, marks={B: changed})
    v.step(at="return best[m][n]", say=f"With the full budget ({m} zeros, {n} ones), at most {best[m][n]} string(s) fit.",
           marks={B: {(m, n): "match"}})
    return best[m][n]
