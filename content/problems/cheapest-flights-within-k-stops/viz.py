def visualize(v, n, flights, src, dst, k):
    INF = float("inf")
    G = "flights (edge weight = price)"
    v.graph(G, list(range(n)), [[a, b, p] for a, b, p in flights], directed=True)
    cost = [INF] * n
    cost[src] = 0
    show = lambda: ["∞" if c == INF else c for c in cost]
    cv = show()
    v.array("cost", cv)
    v.step(at="cost[src] = 0", say=f"Start at city {src} for free. With at most {k} stop" + ("" if k == 1 else "s")
           + f", a route may use up to {k + 1} flight" + ("" if k == 0 else "s") + ", so we run that many rounds.",
           pointers={G: {"src": src, "dst": dst}}, marks={G: {src: "hit"}})
    for rnd in range(1, k + 2):
        prev = cost[:]
        better = []
        for a, b, p in flights:
            if prev[a] + p < cost[b]:
                cost[b] = prev[a] + p
                better.append((a, b, p))
        cv[:] = show()
        say = (f"Round {rnd}: extend only the prices known before this round by one flight. "
               + ("; ".join(f"{a} → {b} costs {prev[a]} + {p} = {prev[a] + p}" for a, b, p in better) + "."
                  if better else "Nothing gets cheaper."))
        v.step(at="prev = cost[:]", say=say, pointers={G: {"src": src, "dst": dst}},
               marks={G: {**{c: "done" for c in range(n) if cost[c] != INF}, **{(a, b): "active" for a, b, _ in better}},
                      "cost": {b: "insert" for _, b, _ in better}})
    ans = -1 if cost[dst] == INF else cost[dst]
    v.step(at="return -1 if cost[dst] == INF", say=(f"No route reaches {dst} within {k + 1} flights: -1." if ans == -1 else
           f"The cheapest route to {dst} with at most {k} stop" + ("" if k == 1 else "s") + f" costs {ans}."),
           marks={G: {dst: "miss" if ans == -1 else "match"}})
    return ans
