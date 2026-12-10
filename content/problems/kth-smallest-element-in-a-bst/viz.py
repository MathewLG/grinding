def visualize(v, root, k):
    v.tree("tree", root)
    svals = []
    v.array("stack", svals)
    visited = {}
    stack = []
    node = root
    count = 0

    def marks(extra=None, mark="active"):
        m = {x: "done" for x in visited}
        for s in stack:
            m[s] = "push"
        if extra is not None:
            m[extra] = mark
        return {"tree": m}
    v.step(at="node = root",
           say=(f"An inorder walk (left subtree, node, right subtree) visits a BST's values in increasing order. "
                f"Walk it and stop at the {k}th value."), pointers={"tree": {"node": root}}, vars={"k": k})
    while True:
        went = []
        while node:
            stack.append(node)
            svals.append(node.val)
            went.append(node.val)
            node = node.left
        if went:
            v.step(at="stack.append(node)",
                   say=(f"Go left as far as possible, saving {', '.join(map(str, went))} on the stack: each must be "
                        f"visited after everything smaller below it."), marks=marks(), vars={"visited": count, "k": k})
        node = stack.pop()
        svals.pop()
        count += 1
        visited[node] = True
        if count == k:
            v.step(at="return node.val",
                   say=f"{node.val} is the {count}{'st' if count == 1 else 'nd' if count == 2 else 'rd' if count == 3 else 'th'} smallest value. Answer: {node.val}.",
                   pointers={"tree": {"node": node}}, marks=marks(node, "hit"), vars={"visited": count, "k": k})
            return node.val
        v.step(at="node = stack.pop()",
               say=(f"Pop {node.val}: nothing smaller is left unvisited, so it's value number {count}. Not the {k}th yet; "
                    f"continue into its right subtree, whose values come next."),
               pointers={"tree": {"node": node}}, marks=marks(node), vars={"visited": count, "k": k})
        node = node.right
