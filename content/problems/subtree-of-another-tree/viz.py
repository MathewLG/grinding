def visualize(v, root, subRoot):
    v.tree("root", root)
    v.tree("subRoot", subRoot)
    tried = {}

    def same(a, b, seen_a, seen_b):
        if not a and not b:
            return True
        if not a or not b or a.val != b.val:
            if a is not None:
                seen_a[a] = "mismatch"
            if b is not None:
                seen_b[b] = "mismatch"
            return False
        seen_a[a], seen_b[b] = "match", "match"
        return same(a.left, b.left, seen_a, seen_b) and same(a.right, b.right, seen_a, seen_b)

    def search(node):
        if not node:
            return False
        seen_a, seen_b = {}, {}
        ok = same(node, subRoot, seen_a, seen_b)
        base = {x: "skip" for x in tried}
        if ok:
            v.step(at="return True  # a full copy",
                   say=(f"Starting at this {node.val}, every node matches subRoot in value and shape, including the "
                        f"missing children. Answer: True."),
                   pointers={"root": {"start": node}}, marks={"root": {**base, **seen_a}, "subRoot": seen_b})
            return True
        if not any(m == "match" for m in seen_a.values()):
            why = f"{node.val} isn't subRoot's root value {subRoot.val if subRoot else 'None'}, so it fails right away"
        else:
            why = ("the top part matches, but further down the two trees disagree "
                   "(a different value, or a node on one side only)")
        v.step(at="if self.same(root, subRoot):",
               say=f"Try a copy starting at {node.val}: {why}. Keep searching in its left and right subtrees.",
               pointers={"root": {"start": node}}, marks={"root": {**base, **seen_a}, "subRoot": seen_b})
        tried[node] = True
        return search(node.left) or search(node.right)
    if not root:
        v.step(at="return False  # nothing left", say="The big tree is empty, so it can't contain subRoot. Answer: False.")
        return False
    v.step(at="def isSubtree",
           say=("subRoot must appear as a whole subtree: some node of root plus everything below it. Try each node of "
                "root as the start, and compare the two trees from there."),
           pointers={"root": {"start": root}})
    ans = search(root)
    if not ans:
        v.step(at="return False  # nothing left",
               say="No start position gave a full match. Answer: False.", marks={"root": {x: "skip" for x in tried}})
    return ans
