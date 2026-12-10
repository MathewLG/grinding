def visualize(v, n, edges, distanceThreshold):
    INF = float("inf")
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for a, b, w in edges:
        dist[a][b] = dist[b][a] = min(dist[a][b], w)
    G = "roads"
    v.graph(G, list(range(n)), [[a, b, w] for a, b, w in edges])
    D = "dist (∞ = no route yet)"
    show = [["∞" if x == INF else x for x in row] for row in dist]
    v.dp(D, show, rows=[str(i) for i in range(n)], cols=[str(j) for j in range(n)])

    def refresh():
        for i in range(n):
            for j in range(n):
                show[i][j] = "∞" if dist[i][j] == INF else dist[i][j]

    v.step(at="dist[a][b] = dist[b][a] = min(dist[a][b], w)", say="Start with direct roads only. Floyd-Warshall then lets "
           "cities 0, 1, 2, ... in turn act as a stop in between, keeping any route that gets shorter.")
    for k in range(n):
        changed = {}
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    changed[(i, j)] = "insert"
        refresh()
        say = (f"Allow stops at city {k}: {len(changed)} entr{'y' if len(changed) == 1 else 'ies'} got shorter by going "
               f"i → {k} → j." if changed else f"Allow stops at city {k}: no route gets shorter through it.")
        v.step(at="dist[i][j] = dist[i][k] + dist[k][j]  # going through k", say=say,
               pointers={G: {"k": k}}, marks={D: changed, G: {k: "active"}})
    best, best_count = -1, n + 1
    for i in range(n):
        near = [j for j in range(n) if j != i and dist[i][j] <= distanceThreshold]
        count = len(near)
        if count <= best_count:
            best, best_count = i, count
        v.step(at="if count <= best_count:", say=f"City {i} reaches {count} cit{'y' if count == 1 else 'ies'} within "
               f"{distanceThreshold}: {near or 'none'}. Best so far: city {best} with {best_count}"
               + (" (ties go to the larger index)." if count == best_count else "."),
               pointers={G: {"i": i}}, marks={G: {i: "active", **{j: "hit" for j in near}},
                                             D: {(i, j): "hit" for j in near}})
    v.step(at="return best", say=f"City {best} has the fewest cities within reach ({best_count}).", marks={G: {best: "match"}})
    return best
