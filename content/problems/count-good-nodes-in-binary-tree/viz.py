def visualize(v, root):
    v.tree("tree", root)
    state = {}
    count = [0]

    def marks(active=None):
        m = dict(state)
        if active is not None:
            m[active] = "active"
        return {"tree": m}
    v.step(at="return dfs(root, root.val)",
           say=("A node is good if no node on the path from the root down to it is larger. Walk down, carrying the "
                "largest value seen so far on the path."),
           pointers={"tree": {"node": root}}, vars={"best": root.val})

    def dfs(node, best):
        if not node:
            return 0
        good = node.val >= best
        state[node] = "hit" if good else "miss"
        count[0] += good
        say = (f"{node.val} ≥ {best}, the largest value above it on the path, so it's good." if good
               else f"{node.val} < {best}: a larger value ({best}) sits above it on the path, so it's not good.")
        if node.val > best:
            say += f" Its children must now beat {node.val}."
        v.step(at="good = 1 if node.val >= best else 0", say=say, pointers={"tree": {"node": node}},
               marks=marks(node), vars={"best": best, "good so far": count[0]})
        best = max(best, node.val)
        return good + dfs(node.left, best) + dfs(node.right, best)
    ans = dfs(root, root.val)
    v.step(at="return good + dfs(node.left, best) + dfs(node.right, best)",
           say=f"Adding up the good nodes over the whole tree gives {ans}.", marks=marks(), vars={"answer": ans})
    return ans
