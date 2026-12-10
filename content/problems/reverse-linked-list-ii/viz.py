def visualize(v, head, left, right):
    dummy = ListNode(0, head)
    nodes = [dummy]
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    before = nodes[left - 1]
    first = before.next
    v.step(at="first = before.next  # will end up last in the reversed part",
           say=f"Reverse positions {left}..{right}. 'before' is the node just before the section (the dummy if left = 1); 'first' = {first.val} starts the section and will end up last.",
           pointers={"list": {"before": before, "first": first}}, marks={"list": {x: "active" for x in nodes[left:right + 1]}})
    for i in range(right - left):
        moved = first.next
        first.next = moved.next
        moved.next = before.next
        before.next = moved
        sec = []
        nd = before.next
        for _ in range(right - left + 1):
            sec.append(nd.val)
            nd = nd.next
        v.step(at="before.next = moved  # and put it at the front of the section",
               say=f"Take {moved.val} (right after {first.val}) out and insert it right after 'before'. Section now: {sec}.",
               pointers={"list": {"before": before, "first": first, "moved": moved}}, marks={"list": {moved: "insert"}})
    vals = []
    nd = dummy.next
    while nd:
        vals.append(nd.val)
        nd = nd.next
    v.step(at="return dummy.next", say=f"{right - left} moves reversed the section in one pass: {vals}.")
    return dummy.next
