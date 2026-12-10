def visualize(v, n, edges):
    G = "graph"
    v.graph(G, list(range(n)), [list(e) for e in edges])
    if len(edges) != n - 1:
        v.step(at="if len(edges) != n - 1:", say=f"{len(edges)} edges for {n} nodes. A tree on {n} nodes has exactly "
               f"{n - 1}: " + ("with more, some edge must close a cycle." if len(edges) > n - 1 else
                               "with fewer, some node can't be connected."), marks={G: {}})
        return False
    v.step(at="if len(edges) != n - 1:", say=f"{len(edges)} edges for {n} nodes: the right count for a tree. Now check "
           f"that they connect everything.")
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen = {0}
    stack = [0]
    v.array("stack", stack)
    v.step(at="stack = [0]", say="Start a search at node 0.", marks={G: {0: "hit"}})
    while stack:
        node = stack.pop()
        new = []
        for nxt in adj[node]:
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
                new.append(nxt)
        m = {c: "done" for c in seen}
        m[node] = "active"
        m.update({(node, x): "active" for x in new})
        v.step(at="node = stack.pop()", say=f"Visit node {node}. " + (
            f"Unseen neighbors {', '.join(map(str, new))} join the stack." if new else "No unseen neighbors."),
            pointers={G: {"node": node}}, marks={G: m, "stack": {i: "push" for i in range(len(stack) - len(new), len(stack))}})
    ok = len(seen) == n
    missing = [c for c in range(n) if c not in seen]
    v.step(at="return len(seen) == n", say=(f"The search reached all {n} nodes with exactly {n - 1} edges, so there's no "
           f"cycle: it's a tree." if ok else f"Nodes {', '.join(map(str, missing))} were never reached: the graph is "
           f"split, so it's not a tree."), marks={G: {**{c: "done" for c in seen}, **{c: "miss" for c in missing}}})
    return ok
