def visualize(v, root):
    v.tree("tree", root)
    h = {}
    state = {"best": 0, "at": None}

    def marks(active=None):
        m = {x: "done" for x in h}
        if state["at"] is not None:
            m[state["at"]] = "hit"
        if active is not None:
            m[active] = "active"
        return {"tree": m}

    def go(node):
        if not node:
            return 0
        left = go(node.left)
        right = go(node.right)
        through = left + right
        if through > state["best"]:
            state["best"], state["at"] = through, node
            verdict = f"That beats the best so far, so best = {through}."
        else:
            verdict = f"That doesn't beat the best so far ({state['best']})."
        v.step(at="best = max(best, left + right)",
               say=(f"At {node.val}: the left side is {left} edges deep and the right side {right}, so the longest path "
                    f"that bends here has {left} + {right} = {through} edges. {verdict}"),
               pointers={"tree": {"node": node}}, marks=marks(node),
               vars={"left": left, "right": right, "best": state["best"]})
        h[node] = 1 + max(left, right)
        v.step(at="return 1 + max(left, right)",
               say=(f"{node.val} reports height {h[node]} to its parent: a path coming from above can continue down "
                    f"only one side, so it takes the taller one."),
               pointers={"tree": {"node": node}}, marks=marks(),
               vars={"height": h[node], "best": state["best"]})
        return h[node]
    v.step(at="best = 0",
           say=("The longest path must bend at some node: it goes down the left side and down the right side. Compute "
                "every node's height once, from the bottom up, and try each node as the bend."),
           pointers={"tree": {"node": root}} if root else None)
    go(root)
    v.step(at="return best", say=f"The longest path has {state['best']} edges.", marks=marks(),
           vars={"best": state["best"]})
    return state["best"]
