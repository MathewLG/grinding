def visualize(v, root):
    v.tree("root", root)
    cur = root
    v.step(at="cur = root", say="Goal: a chain of right pointers in pre-order (node, left subtree, right subtree). Fix one node at a time from the top.",
           pointers={"root": {"cur": cur}} if cur else None)
    while cur:
        if cur.left:
            last = cur.left
            while last.right:
                last = last.right
            v.step(at="last = last.right  # the last node of the left subtree in pre-order",
                   say=f"{cur.val} has a left subtree. In pre-order it comes right after {cur.val}, and its last node ({last.val}) must be followed by {cur.val}'s right subtree ({cur.right.val if cur.right else 'None'}).",
                   pointers={"root": {"cur": cur, "last": last}}, marks={"root": {cur: "active", last: "hit"}})
            last.right = cur.right
            cur.right = cur.left
            cur.left = None
            v.step(at="cur.left = None",
                   say=f"Hang the right subtree under {last.val}, move the left subtree to the right of {cur.val}, and clear the left pointer. No extra memory used.",
                   pointers={"root": {"cur": cur}}, marks={"root": {cur: "done"}})
        else:
            v.step(at="cur = cur.right", say=f"{cur.val} has no left child: it's already in place. Move right.",
                   pointers={"root": {"cur": cur}}, marks={"root": {cur: "done"}})
        cur = cur.right
    v.step(at="cur = cur.right", say="Every node now has only a right child, in pre-order.")
    return root
