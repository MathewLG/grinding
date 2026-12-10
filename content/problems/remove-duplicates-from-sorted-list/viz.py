def visualize(v, head):
    nodes = []
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    cur = head
    v.step(at="cur = head", say="The list is sorted, so copies of a value sit next to each other. Walk with cur and unlink any next node that repeats cur's value.",
           pointers={"list": {"cur": cur}} if cur else None)
    gone = {}
    while cur and cur.next:
        if cur.next.val == cur.val:
            dup = cur.next
            gone[dup] = "skip"
            cur.next = cur.next.next
            v.step(at="cur.next = cur.next.next  # unlink the copy; stay to check the new next",
                   say=f"The next node repeats {cur.val}: unlink it. Don't move yet, the new next might be another {cur.val}.",
                   pointers={"list": {"cur": cur}}, marks={"list": dict(gone)})
        else:
            v.step(at="cur = cur.next", say=f"Next value {cur.next.val} differs from {cur.val}: move on.",
                   pointers={"list": {"cur": cur.next}}, marks={"list": dict(gone)})
            cur = cur.next
    vals = []
    node = head
    while node:
        vals.append(node.val)
        node = node.next
    v.step(at="return head", say=f"Each value appears once: {vals}. The head never changes, since the first node always stays.",
           marks={"list": dict(gone)})
    return head
