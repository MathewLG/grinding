def visualize(v, root):
    v.tree("root", root)
    marks = {}

    def height(node, go_left):
        h = 0
        while node:
            h += 1
            node = node.left if go_left else node.right
        return h

    def nodes_of(node):
        out, st = [], [node]
        while st:
            x = st.pop()
            if x:
                out.append(x)
                st += [x.left, x.right]
        return out

    def count(node):
        if not node:
            return 0
        hl, hr = height(node, True), height(node, False)
        if hl == hr:
            for x in nodes_of(node):
                marks[x] = "done"
            c = (1 << hl) - 1
            v.step(at="return (1 << hl) - 1  # a perfect tree: 2^h - 1 nodes, no need to look inside",
                   say=f"Under {node.val}, the leftmost and rightmost paths both have {hl} level(s), so this subtree is perfect: 2^{hl} - 1 = {c} nodes, counted without visiting them.",
                   pointers={"root": {"node": node}}, marks={"root": dict(marks)})
            return c
        marks[node] = "active"
        v.step(at="return 1 + self.countNodes(root.left) + self.countNodes(root.right)",
               say=f"Under {node.val}, the left path has {hl} levels but the right path only {hr}: the last level is partly filled. Count this node and ask each subtree. In a complete tree, at least one of them is perfect.",
               pointers={"root": {"node": node}}, marks={"root": dict(marks)})
        r = 1 + count(node.left) + count(node.right)
        marks[node] = "done"
        return r

    if not root:
        v.step(at="return 0", say="An empty tree has 0 nodes.")
        return 0
    ans = count(root)
    v.step(at="return 1 + self.countNodes(root.left) + self.countNodes(root.right)",
           say=f"Total: {ans} nodes. Only one path per level was explored in full; every perfect subtree was counted by formula.",
           marks={"root": dict(marks)})
    return ans
