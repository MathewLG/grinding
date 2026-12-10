import heapq


def visualize(v, times, n, k):
    adj = [[] for _ in range(n + 1)]
    for u, x, w in times:
        adj[u].append((x, w))
    G = "network (edge weight = travel time)"
    v.graph(G, list(range(1, n + 1)), [[u, x, w] for u, x, w in times], directed=True)
    dist = {}
    heap = [(0, k)]
    v.heap("heap (time, node)", heap, show=lambda e: f"{e[0]}→{e[1]}")
    v.map("dist (final times)", dist)
    v.step(at="heap = [(0, k)]", say=f"The signal starts at node {k} at time 0. The heap always hands us the earliest "
           f"pending arrival.", pointers={G: {"k": k}}, marks={G: {k: "hit"}})
    while heap:
        d, node = heapq.heappop(heap)
        if node in dist:
            v.step(at="continue  # already reached", say=f"Pop ({d}, {node}): node {node} was already reached at "
                   f"time {dist[node]}, so this slower route is ignored.", pointers={G: {"node": node}},
                   marks={G: {**{x: "done" for x in dist}, node: "skip"}})
            continue
        dist[node] = d
        pushed = []
        for nxt, w in adj[node]:
            if nxt not in dist:
                heapq.heappush(heap, (d + w, nxt))
                pushed.append(f"{nxt} at {d} + {w} = {d + w}")
        v.step(at="dist[node] = d", say=f"Pop ({d}, {node}): the earliest pending arrival, so nothing can reach node "
               f"{node} sooner (every other route is already at least {d}). Final time {d}."
               + (f" Push arrivals: {'; '.join(pushed)}." if pushed else " No new arrivals to push."),
               pointers={G: {"node": node}},
               marks={G: {**{x: "done" for x in dist}, node: "active",
                          **{(node, x): "active" for x, _ in adj[node] if x not in dist}},
                      "dist (final times)": {node: "insert"}})
    if len(dist) == n:
        last = max(dist, key=dist.get)
        v.step(at="return max(dist.values())", say=f"Every node heard the signal. The last one is node {last}, at time "
               f"{dist[last]}: that's the answer.", marks={G: {**{x: "done" for x in dist}, last: "match"}})
        return dist[last]
    missing = [x for x in range(1, n + 1) if x not in dist]
    v.step(at="return max(dist.values())", say=f"Node{'s' if len(missing) > 1 else ''} {', '.join(map(str, missing))} "
           f"never heard the signal: no edges lead there from {k}. Answer -1.",
           marks={G: {**{x: "done" for x in dist}, **{x: "miss" for x in missing}}})
    return -1
