def visualize(v, root):
    v.tree("root", root)
    ok = {}

    def name(n):
        return "None" if n is None else str(n.val)

    def mirror(a, b):
        if not a and not b:
            return True
        if not a or not b or a.val != b.val:
            bad = {x: "mismatch" for x in (a, b) if x is not None}
            why = (f"one side has {name(a)} and the other {name(b)}" if (not a or not b)
                   else f"the values differ ({a.val} vs {b.val})")
            v.step(at="return False  # shape or value breaks the mirror",
                   say=f"These mirror positions don't match: {why}. Not symmetric.",
                   pointers={"root": {k: n for k, n in (("a", a), ("b", b)) if n is not None}},
                   marks={"root": {**{x: "match" for x in ok}, **bad}})
            return False
        ok[a] = ok[b] = True
        v.step(at="return mirror(a.left, b.right) and mirror(a.right, b.left)  # outer pair, inner pair",
               say=f"Both mirror positions hold {a.val}. Next, the outer pair ({name(a.left)} with {name(b.right)}) and the inner pair ({name(a.right)} with {name(b.left)}) must match.",
               pointers={"root": {"a": a, "b": b}}, marks={"root": {x: "match" for x in ok}})
        return mirror(a.left, b.right) and mirror(a.right, b.left)

    if not root:
        v.step(at="return not root or mirror(root.left, root.right)", say="An empty tree is symmetric.")
        return True
    v.step(at="return not root or mirror(root.left, root.right)",
           say="The tree is symmetric when its left subtree is the mirror image of its right subtree. Compare them pair by pair: outside with outside, inside with inside.",
           pointers={"root": {"root": root}})
    ans = mirror(root.left, root.right)
    if ans:
        v.step(at="return True  # both sides empty", say="Every mirror pair matched, including the empty ones. Symmetric.",
               marks={"root": {**{x: "match" for x in ok}, root: "match"}})
    return ans
