def visualize(v, root):
    v.tree("root", root)
    best = None
    prev = None
    prev_node = None
    done = {}
    v.step(at="prev = None  # the previous value in sorted (in-order) order",
           say="In a BST, an in-order walk (left, node, right) visits values in sorted order. The closest pair must be neighbours in that order, so compare each value with the previous one.")

    def inorder(node):
        nonlocal best, prev, prev_node
        if not node:
            return
        inorder(node.left)
        if prev is not None:
            d = node.val - prev
            best = d if best is None else min(best, d)
            v.step(at="best = min(best, node.val - prev)  # neighbours in sorted order",
                   say=f"Next in sorted order: {node.val}. Gap to the previous value {prev} is {d}. Smallest gap so far: {best}.",
                   pointers={"root": {"node": node, "prev": prev_node}}, marks={"root": {**done, node: "active"}}, vars={"best": best})
        else:
            v.step(at="prev = node.val", say=f"{node.val} is the smallest value (the leftmost node): nothing to compare with yet.",
                   pointers={"root": {"node": node}}, marks={"root": {**done, node: "active"}})
        done[node] = "done"
        prev, prev_node = node.val, node
        inorder(node.right)

    inorder(root)
    v.step(at="return best", say=f"The smallest difference between any two values is {best}.", marks={"root": done}, vars={"best": best})
    return best
