def visualize(v, root):
    v.tree("tree", root)
    h = {}
    state = {"bad": None}

    def marks(active=None):
        m = {x: "done" for x in h}
        if state["bad"] is not None:
            m[state["bad"]] = "mismatch"
        if active is not None:
            m[active] = "active"
        return {"tree": m}

    def go(node):
        if not node:
            return 0
        left = go(node.left)
        right = go(node.right)
        if left < 0 or right < 0:
            v.step(at="return -1  # unbalanced",
                   say=f"At {node.val}: a subtree below already reported -1 (unbalanced), so {node.val} passes -1 up without more checks.",
                   pointers={"tree": {"node": node}}, marks=marks(node), vars={"left": left, "right": right})
            return -1
        if abs(left - right) > 1:
            state["bad"] = node
            v.step(at="return -1  # unbalanced",
                   say=(f"At {node.val}: the left height is {left} and the right height is {right}. They differ by "
                        f"{abs(left - right)}, more than 1, so the tree is unbalanced here. Report -1."),
                   pointers={"tree": {"node": node}}, marks=marks(), vars={"left": left, "right": right})
            return -1
        h[node] = 1 + max(left, right)
        v.step(at="return 1 + max(left, right)",
               say=(f"At {node.val}: heights {left} and {right} differ by {abs(left - right)}, which is fine. "
                    f"Its height is 1 + {max(left, right)} = {h[node]}."),
               pointers={"tree": {"node": node}}, marks=marks(), vars={"left": left, "right": right, "height": h[node]})
        return h[node]
    if root is None:
        v.step(at="return height(root) >= 0", say="The tree is empty, which counts as balanced. Answer: True.")
        return True
    v.step(at="def height(node):",
           say=("Compute heights from the bottom up. Each node checks that its two heights differ by at most 1; "
                "if not, it returns -1, and -1 travels up to the root."),
           pointers={"tree": {"node": root}})
    ans = go(root) >= 0
    v.step(at="return height(root) >= 0",
           say=("Every node passed the check, so the tree is balanced. Answer: True." if ans
                else "The root received -1, so the tree is not balanced. Answer: False."),
           marks=marks())
    return ans
