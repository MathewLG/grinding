def visualize(v, points):
    n = len(points)
    label = [f"{x},{y}" for x, y in points]
    edges = []
    G = "tree so far (edge weight = Manhattan distance)"
    v.graph(G, label, edges)
    best = [float("inf")] * n
    best[0] = 0
    shown = ["∞" if b == float("inf") else b for b in best]
    v.array("best (cheapest link from the tree)", shown)
    via = [None] * n
    in_tree = [False] * n
    total = 0
    v.step(at="best[0] = 0", say=f"Grow the tree from point ({label[0]}). best[j] will hold the cheapest link from "
           f"the tree to point j; nothing is known yet except point 0, which costs 0.", vars={"total": 0})
    for _ in range(n):
        i = min((j for j in range(n) if not in_tree[j]), key=lambda j: best[j])
        in_tree[i] = True
        total += best[i]
        if via[i] is not None:
            edges.append([label[via[i]], label[i], best[i]])
        xi, yi = points[i]
        cheaper = []
        for j in range(n):
            if not in_tree[j]:
                d = abs(xi - points[j][0]) + abs(yi - points[j][1])
                if d < best[j]:
                    best[j] = d
                    via[j] = i
                    cheaper.append(j)
        shown[:] = ["·" if in_tree[j] else ("∞" if best[j] == float("inf") else best[j]) for j in range(n)]
        say = (f"The closest point outside the tree is ({label[i]})" + (f", {best[i]} away from ({label[via[i]]})" if via[i] is not None else "")
               + f". Add it; total = {total}. "
               + (f"It offers cheaper links to {', '.join(f'({label[j]})' for j in cheaper)}." if cheaper else
                  "It doesn't offer a cheaper link to any remaining point."))
        mk = {label[j]: "done" for j in range(n) if in_tree[j]}
        mk[label[i]] = "active"
        if via[i] is not None and edges:
            mk[(edges[-1][0], edges[-1][1])] = "active"
        v.step(at="total += best[i]", say=say, pointers={G: {"add": label[i]}}, vars={"total": total},
               marks={G: mk, "best (cheapest link from the tree)": {j: "insert" for j in cheaper}})
    v.step(at="return total", say=f"All {n} points are connected with {n - 1} links costing {total} in total.",
           vars={"total": total})
    return total
