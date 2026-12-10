def visualize(v, head):
    dummy = ListNode(0, head)
    nodes = [dummy]
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    prev = dummy
    v.step(at="dummy = ListNode(0, head)", say="A dummy node before the head means every pair has a node before it, including the first pair.",
           pointers={"list": {"prev": prev}})
    while prev.next and prev.next.next:
        a = prev.next
        b = a.next
        v.step(at="b = a.next", say=f"Next pair: a = {a.val}, b = {b.val}. Three links change: prev → b, b → a, a → whatever followed b.",
               pointers={"list": {"prev": prev, "a": a, "b": b}}, marks={"list": {a: "active", b: "active"}})
        a.next = b.next
        b.next = a
        prev.next = b
        v.step(at="prev.next = b  # the node before the pair points to b",
               say=f"Rewired: … → {b.val} → {a.val} → {a.next.val if a.next else 'None'}. Node {a.val} is now the second of the pair, so it's the 'prev' for the next pair.",
               pointers={"list": {"prev": a, "a": a, "b": b}}, marks={"list": {a: "done", b: "done"}})
        prev = a
    vals = []
    node = dummy.next
    while node:
        vals.append(node.val)
        node = node.next
    v.step(at="return dummy.next", say=f"No full pair left. Result: {vals}.", pointers={"list": {"head": dummy.next}} if dummy.next else None)
    return dummy.next
