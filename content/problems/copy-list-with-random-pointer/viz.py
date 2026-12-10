def visualize(v, head):
    originals = []
    node = head
    while node:
        originals.append(node)
        node = node.next
    index = {id(n): i for i, n in enumerate(originals)}
    rand = [None if n.random is None else index[id(n.random)] for n in originals]
    v.array("random of node i (an index)", rand)
    nodes, rows = list(originals), {id(n): 0 for n in originals}
    v.linked("originals (top) and copies (bottom)", nodes, rows=rows)
    L = "originals (top) and copies (bottom)"
    copy = v.map("copy: original index → copy", {})
    made = {}
    v.step(at="copy = {None: None}",
           say="Each node has next and random. A copy's random must point to a COPY, which may not exist yet when we reach it. "
               "So: pass 1 creates every copy and records original → copy in a map; pass 2 wires the pointers through the map."
               if originals else "The list is empty, so the copy is empty too.")
    for i, n in enumerate(originals):
        c = Node(n.val)
        made[id(n)] = c
        nodes.append(c)
        rows[id(c)] = 1
        copy[i] = f"copy of {n.val}"
        v.step(at="copy[node] = Node(node.val)", say=f"Pass 1: create a copy of node {i} (value {n.val}). Its pointers stay empty for now.",
               pointers={L: {"node": n}}, marks={L: {c: "insert"}, "copy: original index → copy": {i: "insert"}})
    for i, n in enumerate(originals):
        c = made[id(n)]
        c.next = made[id(n.next)] if n.next else None
        c.random = made[id(n.random)] if n.random else None
        v.step(at="copy[node].random = copy[node.random]",
               say=f"Pass 2, node {i}: its next is {'node ' + str(i + 1) if n.next else 'None'} and its random is "
                   f"{'node ' + str(rand[i]) if rand[i] is not None else 'None'}; look both up in the map so the copy points to copies.",
               pointers={L: {"node": n}}, marks={L: {c: "active"}, "random of node i (an index)": {i: "active"}})
    v.step(at="return copy[head]",
           say="Every copy is wired to other copies only. Return the copy of the head." if originals else "Return None.",
           marks={L: {made[id(n)]: "done" for n in originals}})
    return made[id(head)] if head else None
