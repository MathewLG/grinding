from collections import deque


def visualize(v, node):
    if node is None:
        v.step(at="return None", say="The graph is empty: there is nothing to copy.")
        return None
    # collect the original graph for drawing
    order, seen, q = [], {node}, deque([node])
    while q:
        x = q.popleft()
        order.append(x)
        for y in x.neighbors:
            if y not in seen:
                seen.add(y)
                q.append(y)
    o_nodes = sorted(x.val for x in order)
    o_edges = sorted({(min(x.val, y.val), max(x.val, y.val)) for x in order for y in x.neighbors})
    v.graph("original", o_nodes, [list(e) for e in o_edges])
    c_nodes, c_edges = [], []
    v.graph("copy", c_nodes, c_edges)
    copies = {node: Node(node.val)}
    c_nodes.append(node.val)
    queue = deque([node])
    v.step(at="copies = {node: Node(node.val)}", say=f"Copy node {node.val} first. The dict maps each original to its copy: it "
           "tells us whether a node was already copied, and where its copy is, so every edge can be wired to the right copy.",
           pointers={"original": {"start": node.val}}, marks={"original": {node.val: "insert"}, "copy": {node.val: "insert"}})
    budget = [100]
    linked = set()
    while queue:
        cur = queue.popleft()
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at="cur = queue.popleft()", say=f"Visit node {cur.val}: wire its copy to the copies of its neighbors "
                   f"({', '.join(str(n.val) for n in cur.neighbors) or 'none'}).", pointers={"original": {"cur": cur.val}},
                   marks={"original": {x.val: "done" for x in copies}})
        for nb in cur.neighbors:
            new = nb not in copies
            if new:
                copies[nb] = Node(nb.val)
                c_nodes.append(nb.val)
                queue.append(nb)
            copies[cur].neighbors.append(copies[nb])
            e = (min(cur.val, nb.val), max(cur.val, nb.val))
            if e not in linked:
                linked.add(e)
                c_edges.append(list(e))
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at="copies[cur].neighbors.append(copies[nb])",
                       say=(f"{nb.val} has no copy yet: create it and queue {nb.val} to visit later. " if new else
                            f"{nb.val} was already copied: reuse that copy (never create two). ") +
                           f"Add copy {nb.val} to copy {cur.val}'s neighbors.",
                       pointers={"original": {"cur": cur.val}},
                       marks={"original": {nb.val: "insert" if new else "hit", (cur.val, nb.val): "active"},
                              "copy": {nb.val: "insert" if new else "hit", tuple(e): "active"}})
    v.step(at="return copies[node]", say=f"Every node was visited once and every edge mirrored: return the copy of node {node.val}.",
           marks={"copy": {x: "done" for x in c_nodes}})
    return copies[node]
