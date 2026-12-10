def visualize(v, edges):
    n = len(edges)
    G = "graph"
    v.graph(G, list(range(1, n + 1)), [list(e) for e in edges])
    parent = list(range(n + 1))
    v.union_find("parent", parent, hide=[0])

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    v.step(at="parent = list(range(len(edges) + 1))", say=f"{n} nodes and {n} edges: a tree on {n} nodes has {n - 1}, "
           f"so exactly one edge is extra. Every node starts as its own piece: its own root.")
    for i, (a, b) in enumerate(edges):
        ra, rb = find(a), find(b)
        done = {tuple(e): "done" for e in edges[:i]}
        if ra == rb:
            v.step(at="if ra == rb:", say=f"Edge {a}-{b}: both are already in the piece led by {ra}, so {a} and {b} "
                   f"were connected before this edge. It closes the cycle: return [{a}, {b}].",
                   pointers={G: {"a": a, "b": b}, "parent": {"a": a, "b": b}}, marks={G: {**done, (a, b): "mismatch"}})
            return [a, b]
        parent[ra] = rb
        v.step(at="parent[ra] = rb", say=f"Edge {a}-{b}: {a} is led by {ra} and {b} by {rb}, different pieces. Point "
               f"{ra} at {rb} to merge them.", pointers={G: {"a": a, "b": b}, "parent": {"a": a, "b": b}},
               marks={G: {**done, (a, b): "hit"}, "parent": {ra: "insert"}})
    return []
