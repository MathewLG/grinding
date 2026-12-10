def visualize(v, root):
    v.tree("tree", root)
    out = []
    v.array("tokens", out)
    written = {}
    v.step(at="write(root)",
           say=("Serialize with a preorder walk: write a node's value, then its left subtree, then its right subtree, "
                "and write '#' for every missing child, so the shape is recorded too."),
           pointers={"tree": {"node": root}} if root else None)

    def write(node):
        if not node:
            out.append("#")
            return
        out.append(str(node.val))
        written[node] = True
        v.step(at="out.append(str(node.val))",
               say=f"Write {node.val}, then everything in its left subtree, then its right subtree.",
               pointers={"tree": {"node": node}}, marks={"tree": {**{x: "done" for x in written}, node: "active"},
                                                        "tokens": {len(out) - 1: "insert"}})
        write(node.left)
        write(node.right)
    write(root)
    data = ",".join(out)
    v.step(at='return ",".join(out)',
           say=f"The string is {data!r}. Each '#' is a missing child; without them, different shapes could give the same string.",
           marks={"tree": {x: "done" for x in written}}, vars={"data": data})
    holder = {"root": None}
    v.tree("rebuilt", lambda: holder["root"])
    pos = [0]
    built = {}

    def read(attach):
        tok = out[pos[0]]
        pos[0] += 1
        if tok == "#":
            return None
        node = TreeNode(int(tok))
        attach(node)
        built[node] = True
        v.step(at="node = TreeNode(int(tok))",
               say=(f"Deserialize: token {pos[0] - 1} is {tok}. Make a node; the tokens that follow describe its left "
                    f"subtree first (until its '#'s close it), then its right subtree."),
               pointers={"tokens": {"i": pos[0] - 1}, "rebuilt": {"node": node}},
               marks={"rebuilt": {**{x: "done" for x in built}, node: "insert"}})

        def set_left(c):
            node.left = c

        def set_right(c):
            node.right = c
        read(set_left)
        read(set_right)
        return node

    def set_root(c):
        holder["root"] = c
    res = read(set_root)
    v.step(at="return read()",
           say="All tokens are used and the rebuilt tree has the same shape and values as the original.",
           marks={"rebuilt": {x: "done" for x in built}})
    return res
