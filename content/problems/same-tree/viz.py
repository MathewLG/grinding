def visualize(v, p, q):
    v.tree("p", p)
    v.tree("q", q)
    ok_p, ok_q = {}, {}

    def marks(extra_p=None, extra_q=None, mark="active"):
        mp, mq = {x: "match" for x in ok_p}, {x: "match" for x in ok_q}
        if extra_p is not None:
            mp[extra_p] = mark
        if extra_q is not None:
            mq[extra_q] = mark
        return {"p": mp, "q": mq}

    def name(n):
        return "None" if n is None else str(n.val)

    def go(a, b):
        if not a and not b:
            return True
        if not a or not b:
            v.step(at="return False  # one side",
                   say=(f"Here p has {name(a)} but q has {name(b)}: one tree has a node where the other has none, "
                        f"so the shapes differ. Answer: False."),
                   pointers={"p": {"p": a}, "q": {"q": b}}, marks=marks(a, b, "mismatch"))
            return False
        if a.val != b.val:
            v.step(at="return False  # one side",
                   say=f"Both trees have a node here, but the values differ ({a.val} vs {b.val}). Answer: False.",
                   pointers={"p": {"p": a}, "q": {"q": b}}, marks=marks(a, b, "mismatch"))
            return False
        ok_p[a], ok_q[b] = True, True
        v.step(at="return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)",
               say=f"Both nodes hold {a.val}, so they match. Now both left subtrees must match, and then both right subtrees.",
               pointers={"p": {"p": a}, "q": {"q": b}}, marks=marks())
        return go(a.left, b.left) and go(a.right, b.right)
    if not p and not q:
        v.step(at="return True  # both empty", say="Both trees are empty, so they are the same. Answer: True.")
        return True
    v.step(at="if not p and not q:",
           say="Walk both trees in lockstep: at each position, both must be empty, or both must have a node with the same value.",
           pointers={"p": {"p": p}, "q": {"q": q}})
    ans = go(p, q)
    if ans:
        v.step(at="return True  # both empty",
               say="Every position matched in value and shape, and every missing child is missing in both. Answer: True.",
               marks=marks())
    return ans
