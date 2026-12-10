def visualize(v, root):
    v.tree("tree", root)
    depth = {}

    def marks(active=None):
        m = {x: "done" for x in depth}
        if active is not None:
            m[active] = "active"
        return {"tree": m}

    def go(node):
        if not node:
            return 0
        v.step(at="left = self.maxDepth(root.left)",
               say=f"At {node.val}: before answering, ask the left subtree for its depth.",
               pointers={"tree": {"root": node}}, marks=marks(node))
        left = go(node.left)
        right = go(node.right)
        depth[node] = 1 + max(left, right)
        side = "the two sides are equal" if left == right else ("the left side is deeper" if left > right else "the right side is deeper")
        v.step(at="return 1 + max(left, right)",
               say=(f"At {node.val}: left depth {left}, right depth {right}, and {side}. Counting {node.val} itself, "
                    f"the depth here is 1 + {max(left, right)} = {depth[node]}."),
               pointers={"tree": {"root": node}}, marks=marks(),
               vars={"left": left, "right": right, "depth": depth[node]})
        return depth[node]
    if root is None:
        v.step(at="return 0  # an empty", say="The tree is empty, so its depth is 0.")
        return 0
    v.step(at="if not root:",
           say="The depth of a tree is 1 (the root) plus the depth of its deeper subtree. An empty subtree has depth 0.",
           pointers={"tree": {"root": root}})
    ans = go(root)
    v.step(at="return 1 + max(left, right)", say=f"The longest root-to-leaf path has {ans} nodes, so the answer is {ans}.",
           pointers={"tree": {"root": root}}, marks=marks(), vars={"depth": ans})
    return ans
