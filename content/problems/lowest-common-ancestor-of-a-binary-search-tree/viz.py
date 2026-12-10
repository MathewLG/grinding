def visualize(v, root, p, q):
    v.tree("tree", root)
    lo, hi = min(p.val, q.val), max(p.val, q.val)
    passed = {}

    def marks(node):
        m = {x: "skip" for x in passed}
        m[p], m[q] = "hit", "hit"
        m[node] = "active"
        return {"tree": m}
    v.step(at="node = root",
           say=(f"In a BST, smaller values live to the left and larger to the right. Start at the root and look for "
                f"the first node where {p.val} and {q.val} stop going the same way."),
           pointers={"tree": {"node": root, "p": p, "q": q}}, marks=marks(root), vars={"p": p.val, "q": q.val})
    node = root
    while node:
        if hi < node.val:
            v.step(at="node = node.left  # both",
                   say=f"{p.val} and {q.val} are both smaller than {node.val}, so both are in its left subtree. Go left.",
                   pointers={"tree": {"node": node, "p": p, "q": q}}, marks=marks(node))
            passed[node] = True
            node = node.left
        elif lo > node.val:
            v.step(at="node = node.right  # both",
                   say=f"{p.val} and {q.val} are both larger than {node.val}, so both are in its right subtree. Go right.",
                   pointers={"tree": {"node": node, "p": p, "q": q}}, marks=marks(node))
            passed[node] = True
            node = node.right
        else:
            why = (f"{node.val} is one of the two nodes, and the other is below it"
                   if node.val in (p.val, q.val) else f"{lo} < {node.val} < {hi}: one goes left and the other right")
            v.step(at="return node  # they split",
                   say=f"At {node.val}: {why}. This is the lowest node that has both below it (or is one of them).",
                   pointers={"tree": {"node": node, "p": p, "q": q}}, marks=marks(node))
            return node
