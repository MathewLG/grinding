def visualize(v, root, targetSum):
    v.tree("root", root)
    seen = {}

    def go(node, need, path):
        if not node:
            return False
        rest = need - node.val
        path = path + [node.val]
        seen[node] = "active"
        if not node.left and not node.right:
            ok = rest == 0
            seen[node] = "match" if ok else "miss"
            v.step(at="return rest == 0  # a leaf: the path ends here",
                   say=f"Leaf {node.val}: the path {' → '.join(map(str, path))} sums to {sum(path)}. {'That is' if ok else 'Not'} {targetSum}.",
                   pointers={"root": {"node": node}}, marks={"root": dict(seen)}, vars={"still needed": rest})
            return ok
        v.step(at="rest = targetSum - root.val", say=f"At {node.val}: the rest of the path below must add up to {need} - {node.val} = {rest}.",
               pointers={"root": {"node": node}}, marks={"root": dict(seen)}, vars={"still needed": rest})
        if go(node.left, rest, path) or go(node.right, rest, path):
            return True
        seen[node] = "skip"
        return False

    if not root:
        v.step(at="return False  # no path at all", say="An empty tree has no root-to-leaf path, whatever the target.")
        return False
    ans = go(root, targetSum, [])
    v.step(at="return self.hasPathSum(root.left, rest) or self.hasPathSum(root.right, rest)",
           say=(f"Found a root-to-leaf path summing to {targetSum}." if ans else f"No root-to-leaf path sums to {targetSum}."),
           marks={"root": dict(seen)})
    return ans
