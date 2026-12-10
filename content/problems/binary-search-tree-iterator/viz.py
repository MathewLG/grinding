def visualize(v, ops, args):
    vals = args[0][0]
    nodes = [None if x is None else TreeNode(x) for x in vals]
    kids = iter(nodes[1:])
    for nd in nodes:
        if nd is None:
            continue
        nd.left = next(kids, None)
        nd.right = next(kids, None)
    root = nodes[0] if nodes else None
    v.tree("tree", root)
    shown = v.stack("stack", [])
    stack = []
    done = {}

    def push_left(node, why):
        added = []
        while node:
            stack.append(node)
            shown.append(node.val)
            added.append(node.val)
            node = node.left
        if added:
            v.step(at="self.stack.append(node)  # smaller values sit further left",
                   say=f"{why} Push the path going left: {added}. The top of the stack is always the smallest value not returned yet.",
                   marks={"tree": {**done, **{n: "active" for n in stack}}})

    push_left(root, "Start at the root.")
    out = [None]
    for op in ops[1:]:
        if op == "next":
            node = stack.pop()
            shown.pop()
            done[node] = "done"
            v.step(at="node = self.stack.pop()  # the smallest value not returned yet",
                   say=f"next(): pop {node.val}. Everything smaller has been returned already.",
                   pointers={"tree": {"node": node}}, marks={"tree": {**done, node: "match"}})
            if node.right:
                push_left(node.right, f"The next values after {node.val} are in its right subtree, starting with that subtree's leftmost node.")
            out.append(node.val)
        else:
            ok = bool(stack)
            v.step(at="return bool(self.stack)", say=f"hasNext(): the stack is {'not ' if ok else ''}empty, so {ok}.",
                   marks={"tree": dict(done)})
            out.append(ok)
    return out
