def visualize(v, root):
    v.tree("tree", root)
    done = set()

    def go(node):
        if not node:
            return None
        node.left, node.right = node.right, node.left
        kids = [c.val for c in (node.left, node.right) if c]
        v.step(at="root.left, root.right = root.right, root.left",
               say=(f"At {node.val}: swap its children. Now {node.left.val if node.left else 'None'} is on the left and "
                    f"{node.right.val if node.right else 'None'} on the right; next, mirror inside each of them."
                    if kids else f"At {node.val}: it's a leaf, so swapping two Nones changes nothing."),
               pointers={"tree": {"root": node}}, marks={"tree": {**{x: "done" for x in done}, node: "active"}})
        go(node.left)
        go(node.right)
        done.add(node)
        v.step(at="return root", say=f"The subtree under {node.val} is fully mirrored.",
               pointers={"tree": {"root": node}}, marks={"tree": {x: "done" for x in done}})
        return node
    if root is None:
        v.step(at="return None  # an empty", say="The tree is empty: its mirror is also empty.")
        return None
    v.step(at="if not root:", say="Mirror the tree: at every node, swap left and right, then do the same inside each subtree.",
           pointers={"tree": {"root": root}})
    return go(root)
