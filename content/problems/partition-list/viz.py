def visualize(v, head, x):
    nodes = []
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    small_vals, big_vals = [], []
    v.step(at="before, after = ListNode(0), ListNode(0)  # dummy heads of two chains",
           say=f"Build two chains with dummy heads: values < {x} go to 'before', the rest to 'after'. Appending at each chain's tail keeps the original order.",
           vars={"x": x})
    marks = {}
    for nd in nodes:
        if nd.val < x:
            small_vals.append(nd.val)
            marks[nd] = "hit"
            v.step(at="b.next = node", say=f"{nd.val} < {x}: append to 'before' → {small_vals}.",
                   pointers={"list": {"node": nd}}, marks={"list": dict(marks)}, vars={"before": str(small_vals), "after": str(big_vals)})
        else:
            big_vals.append(nd.val)
            marks[nd] = "miss"
            v.step(at="a.next = node", say=f"{nd.val} ≥ {x}: append to 'after' → {big_vals}.",
                   pointers={"list": {"node": nd}}, marks={"list": dict(marks)}, vars={"before": str(small_vals), "after": str(big_vals)})
    before, after = ListNode(0), ListNode(0)
    b, a = before, after
    for nd in nodes:
        if nd.val < x:
            b.next = nd
            b = nd
        else:
            a.next = nd
            a = nd
    a.next = None
    b.next = after.next
    res = before.next
    v.step(at="b.next = after.next",
           say=f"End the 'after' chain with None (its last node may still point somewhere old), then hook 'before' to 'after': {small_vals + big_vals}.",
           vars={"before": str(small_vals), "after": str(big_vals)})
    return res
