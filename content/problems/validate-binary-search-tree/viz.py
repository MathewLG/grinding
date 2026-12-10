def visualize(v, root):
    v.tree("tree", root)
    ok = {}

    def fmt(x):
        return "-∞" if x == float("-inf") else ("+∞" if x == float("inf") else str(x))

    def marks(node=None, mark="active"):
        m = {x: "match" for x in ok}
        if node is not None:
            m[node] = mark
        return {"tree": m}
    if root is None:
        v.step(at="return True", say="An empty tree is a valid BST. Answer: True.")
        return True
    v.step(at='return valid(root, float("-inf"), float("inf"))',
           say=("Every node must fit in a range set by all its ancestors: going left caps the values above, going "
                "right sets a floor. The root may be anything."), pointers={"tree": {"node": root}})

    def valid(node, low, high):
        if not node:
            return True
        if not (low < node.val < high):
            v.step(at="return False  # outside",
                   say=(f"{node.val} must be strictly between {fmt(low)} and {fmt(high)} because of its ancestors, "
                        f"but it isn't. Answer: False."),
                   pointers={"tree": {"node": node}}, marks=marks(node, "mismatch"),
                   vars={"low": fmt(low), "high": fmt(high)})
            return False
        ok[node] = True
        v.step(at="return valid(node.left, low, node.val) and valid(node.right, node.val, high)",
               say=(f"{fmt(low)} < {node.val} < {fmt(high)}: it fits. Its left subtree must stay in ({fmt(low)}, {node.val}) "
                    f"and its right subtree in ({node.val}, {fmt(high)})."),
               pointers={"tree": {"node": node}}, marks=marks(node), vars={"low": fmt(low), "high": fmt(high)})
        return valid(node.left, low, node.val) and valid(node.right, node.val, high)
    ans = valid(root, float("-inf"), float("inf"))
    if ans:
        v.step(at="return True", say="Every node fit in its range. Answer: True.", marks=marks())
    return ans
