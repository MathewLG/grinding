def visualize(v, head):
    dummy = ListNode(0, head)
    nodes = [dummy]
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    prev, cur = dummy, head
    marks = {}
    v.step(at="prev = dummy  # last node known to be unique",
           say="Whole runs of repeated values must go, including their first node, so the head may disappear. prev (starting at a dummy) is the last node we're sure to keep.",
           pointers={"list": {"prev": prev, "cur": cur}} if cur else {"list": {"prev": prev}})
    while cur:
        if cur.next and cur.next.val == cur.val:
            val = cur.val
            while cur and cur.val == val:
                marks[cur] = "skip"
                cur = cur.next
            prev.next = cur
            v.step(at="prev.next = cur", say=f"{val} repeats: skip the whole run and link prev ({'dummy' if prev is dummy else prev.val}) to {cur.val if cur else 'None'}.",
                   pointers={"list": {"prev": prev, **({"cur": cur} if cur else {})}}, marks={"list": dict(marks)})
        else:
            marks[cur] = "done"
            v.step(at="prev = cur", say=f"{cur.val} appears once: keep it; prev moves to it.",
                   pointers={"list": {"prev": cur, **({"cur": cur.next} if cur.next else {})}}, marks={"list": dict(marks)})
            prev = cur
            cur = cur.next
    vals = []
    nd = dummy.next
    while nd:
        vals.append(nd.val)
        nd = nd.next
    v.step(at="return dummy.next", say=f"Only values that appeared once remain: {vals}.", marks={"list": dict(marks)})
    return dummy.next
