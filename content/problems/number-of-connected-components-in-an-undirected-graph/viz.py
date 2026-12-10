def visualize(v, n, edges):
    G = "graph"
    v.graph(G, list(range(n)), [list(e) for e in edges])
    parent = list(range(n))
    v.union_find("parent", parent)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    v.step(at="count = n", say=f"Each of the {n} nodes starts as its own piece (its own representative). count = {n}.",
           vars={"count": count})
    for i, (a, b) in enumerate(edges):
        ra, rb = find(a), find(b)
        done = {tuple(e): "done" for e in edges[:i]}
        if ra != rb:
            parent[ra] = rb
            count -= 1
            say = (f"Edge {a}-{b}: {a}'s piece is led by {ra} and {b}'s by {rb}. Different pieces, so point {ra} at {rb}: "
                   f"one piece fewer, count = {count}.")
            mk = "hit"
        else:
            say = (f"Edge {a}-{b}: both are already in the piece led by {ra}. This edge closes a cycle and joins "
                   f"nothing; count stays {count}.")
            mk = "skip"
        v.step(at="if ra != rb:", say=say, pointers={G: {"a": a, "b": b}, "parent": {"a": a, "b": b}},
               marks={G: {**done, (a, b): mk}, "parent": {ra: "insert"} if mk == "hit" else {}}, vars={"count": count})
    v.step(at="return count", say=f"All edges processed: {count} separate piece" + ("" if count == 1 else "s") + ".",
           vars={"count": count})
    return count
