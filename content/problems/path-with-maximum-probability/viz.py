import heapq


def visualize(v, n, edges, succProb, start_node, end_node):
    adj = [[] for _ in range(n)]
    for (a, b), p in zip(edges, succProb):
        adj[a].append((b, p))
        adj[b].append((a, p))
    G = "graph (edge = success probability)"
    v.graph(G, list(range(n)), [[a, b, f"{p:g}"] for (a, b), p in zip(edges, succProb)])
    best = {}
    heap = [(-1.0, start_node)]
    v.heap("heap (probability, node)", heap, show=lambda e: f"{-e[0]:.3g}→{e[1]}")
    v.map("best (final)", best)
    v.step(at="heap = [(-1.0, start_node)]", say=f"Start at node {start_node} with probability 1. Multiplying by a probability "
           "never makes a route more likely, so the most likely pending route can't be beaten later: Dijkstra, with the "
           "largest probability first (stored negated in the min-heap).", marks={G: {start_node: "hit", end_node: "active"}})
    while heap:
        neg, node = heapq.heappop(heap)
        if node in best:
            v.step(at="continue  # already reached", say=f"Pop node {node} at {-neg:.4g}: it was already settled at "
                   f"{best[node]:.4g}, which is at least as likely. Skip.", marks={G: {**{x: "done" for x in best}, node: "skip"}})
            continue
        best[node] = -neg
        if node == end_node:
            v.step(at="return -neg", say=f"Node {node} is the end, popped at {-neg:.4g}: no pending route is more likely, so "
                   "that's the answer.", marks={G: {**{x: "done" for x in best}, node: "match"}, "best (final)": {node: "insert"}})
            return -neg
        pushed = []
        for nxt, p in adj[node]:
            if nxt not in best:
                heapq.heappush(heap, (neg * p, nxt))
                pushed.append(f"{nxt} at {-neg:.3g}·{p:g} = {-neg * p:.3g}")
        v.step(at="best[node] = -neg", say=f"Pop node {node} at {-neg:.4g}: the most likely pending route, so it's final."
               + (f" Push {'; '.join(pushed)}." if pushed else " Nothing new to push."),
               marks={G: {**{x: "done" for x in best}, node: "active", **{(node, x): "active" for x, _ in adj[node] if x not in best}},
                      "best (final)": {node: "insert"}})
    v.step(at="return 0.0  # end_node can't be reached", say=f"The heap is empty and node {end_node} was never reached: 0.",
           marks={G: {**{x: "done" for x in best}, end_node: "miss"}})
    return 0.0
