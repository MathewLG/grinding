def visualize(v, root):
    v.tree("tree", root)
    state = {"best": root.val, "at": root}
    g = {}

    def marks(active=None):
        m = {x: "done" for x in g}
        m[state["at"]] = "hit"
        if active is not None:
            m[active] = "active"
        return {"tree": m}
    v.step(at="best = root.val",
           say=("Every path has a highest node where it bends: it comes up one side and goes down the other. For each "
                "node, compute the best downward sum on each side (dropping negative sides), and try the node as the bend."),
           pointers={"tree": {"node": root}}, vars={"best": root.val})

    def gain(node):
        if not node:
            return 0
        lg, rg = gain(node.left), gain(node.right)
        left, right = max(lg, 0), max(rg, 0)
        through = node.val + left + right
        note = []
        if node.left and lg < 0:
            note.append(f"the left side sums to {lg}, so it's dropped")
        if node.right and rg < 0:
            note.append(f"the right side sums to {rg}, so it's dropped")
        better = through > state["best"]
        if better:
            state["best"], state["at"] = through, node
        v.step(at="best = max(best, node.val + left + right)",
               say=(f"At {node.val}: " + ("; ".join(note) + ". " if note else "") +
                    f"The best path bending here is {left} + {node.val} + {right} = {through}" +
                    (f", a new best." if better else f", not better than {state['best']}.")),
               pointers={"tree": {"node": node}}, marks=marks(node),
               vars={"left": left, "right": right, "best": state["best"]})
        g[node] = node.val + max(left, right)
        v.step(at="return node.val + max(left, right)",
               say=f"{node.val} offers its parent {node.val} + {max(left, right)} = {g[node]}: a path through a parent can continue down only one side.",
               pointers={"tree": {"node": node}}, marks=marks(), vars={"gain": g[node], "best": state["best"]})
        return g[node]
    gain(root)
    v.step(at="return best", say=f"The maximum path sum is {state['best']}.", marks=marks(), vars={"best": state["best"]})
    return state["best"]
