def visualize(v, preorder, inorder):
    holder = {"root": None}
    v.tree("tree", lambda: holder["root"])
    v.array("preorder", preorder)
    v.array("inorder", inorder)
    where = {x: i for i, x in enumerate(inorder)}
    state = {"nxt": 0}
    made = {}
    v.step(at="where = {v: i for i, v in enumerate(inorder)}",
           say=("Preorder lists each root before its subtrees, so preorder[0] is the root. In inorder, the root splits "
                "the values: those before it form the left subtree, those after it the right one. Map each value to "
                "its inorder position for O(1) lookups."),
           pointers={"preorder": {"nxt": 0}})

    def build(lo, hi, attach):
        if lo >= hi:
            return None
        val = preorder[state["nxt"]]
        node = TreeNode(val)
        attach(node)
        mid = where[val]
        v.step(at="mid = where[val]",
               say=(f"The next preorder value, {val}, is the root of the values inorder[{lo}:{hi}]. It sits at inorder "
                    f"index {mid}, so {mid - lo} value{'s go' if mid - lo != 1 else ' goes'} to its left subtree and "
                    f"{hi - mid - 1} to its right subtree."),
               pointers={"preorder": {"nxt": state["nxt"]}, "inorder": {"mid": mid}, "tree": {"node": node}},
               ranges={"inorder": [lo, hi - 1]}, marks={"tree": {**{x: "done" for x in made}, node: "insert"}},
               vars={"lo": lo, "hi": hi, "mid": mid})
        made[node] = True
        state["nxt"] += 1

        def set_left(c):
            node.left = c

        def set_right(c):
            node.right = c
        build(lo, mid, set_left)
        build(mid + 1, hi, set_right)
        return node

    def set_root(c):
        holder["root"] = c
    root = build(0, len(inorder), set_root)
    v.step(at="return build(0, len(inorder))",
           say="Every preorder value has become a node, each placed by its inorder split. The tree is rebuilt.",
           marks={"tree": {x: "done" for x in made}})
    return root
