def visualize(v, equations, values, queries):
    graph = {}
    for (a, b), k in zip(equations, values):
        graph.setdefault(a, []).append((b, k))
        graph.setdefault(b, []).append((a, 1 / k))
    v.array("equations", [f"{a}/{b} = {k:g}" for (a, b), k in zip(equations, values)])
    v.array("queries", [f"{x}/{y}" for x, y in queries])
    out = []
    v.array("answers", out)
    v.step(at="graph = {}  # graph[a] = list of (b, a / b)", say="Turn each equation a / b = k into two weighted edges: a → b with "
           "weight k and b → a with weight 1/k. Then x / y is the product of the weights along any path from x to y.")
    budget = [100]
    for qi, (x, y) in enumerate(queries):
        if x not in graph or y not in graph:
            out.append(-1.0)
            v.step(at="return -1.0  # a variable no equation mentions", say=f"{x}/{y}: "
                   f"{x if x not in graph else y} appears in no equation, so nothing is known about it: -1.",
                   pointers={"queries": {"q": qi}}, marks={"answers": {qi: "miss"}})
            continue
        seen = {x}
        stack = [(x, 1.0)]
        found = -1.0
        while stack:
            node, acc = stack.pop()
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at="node, acc = stack.pop()", say=f"Query {x}/{y}: at {node}, where {x}/{node} = {acc:g}.",
                       pointers={"queries": {"q": qi}}, vars={"node": node, f"{x}/{node}": round(acc, 6)})
            if node == y:
                found = acc
                break
            for nxt, k in graph[node]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append((nxt, acc * k))
        out.append(found)
        if found != -1.0:
            v.step(at="return acc", say=f"Reached {y}: {x}/{y} = {found:g}, the product of the weights along the path.",
                   pointers={"queries": {"q": qi}}, marks={"answers": {qi: "match"}})
        else:
            v.step(at="return -1.0  # x and y are never linked", say=f"Every variable linked to {x} was visited and {y} wasn't "
                   "among them: no equation chain connects them, -1.", pointers={"queries": {"q": qi}}, marks={"answers": {qi: "miss"}})
    v.step(at="return [ratio(x, y) for x, y in queries]", say="Each query is answered by its own search.",
           marks={"answers": {i: "done" for i in range(len(out))}})
    return out
