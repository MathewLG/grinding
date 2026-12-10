def visualize(v, head):
    nodes = []
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    vals = [n.val for n in nodes]
    slow, fast = head, head.next
    v.step(at="slow, fast = head, head.next",
           say=f"Reorder {vals}: first, find the middle. fast moves 2 nodes per step and slow 1, so when fast can't go on, "
               "slow is at the end of the first half.",
           pointers={"list": {"slow": slow, "fast": fast}})
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        v.step(at="fast = fast.next.next", say=f"slow → {slow.val}, fast → {fast.val if fast else 'None'}.",
               pointers={"list": {"slow": slow, "fast": fast}})
    second = slow.next
    slow.next = None
    k = nodes.index(slow)
    v.step(at="slow.next = None",
           say=f"The first half is {vals[:k + 1]}, the second {vals[k + 1:]}. Cut after {slow.val} so they're separate lists.",
           pointers={"list": {"slow": slow, "second": second}}, marks={"list": {n: "done" for n in nodes[k + 1:]}})
    prev = None
    while second:
        nxt = second.next
        second.next = prev
        prev, second = second, nxt
        v.step(at="second.next = prev",
               say=f"Reverse the second half: {prev.val} now points to {prev.next.val if prev.next else 'None'}.",
               pointers={"list": {"prev": prev, "second": second}}, marks={"list": {prev: "insert"}})
    first, second = head, prev
    v.step(at="first, second = head, prev",
           say=f"The back half reversed starts at {prev.val if prev else 'None'}. Now weave: after each front node, insert the next back node.",
           pointers={"list": {"first": first, "second": second}})
    while second:
        tmp1, tmp2 = first.next, second.next
        first.next = second
        second.next = tmp1
        v.step(at="second.next = tmp1",
               say=f"{first.val} → {second.val} → {tmp1.val if tmp1 else 'None'}: the back node {second.val} slots in after {first.val}. "
                   "tmp1 and tmp2 saved where both lists continue.",
               pointers={"list": {"first": tmp1, "second": tmp2}}, marks={"list": {second: "insert"}})
        first, second = tmp1, tmp2
    order = []
    node = head
    while node:
        order.append(node.val)
        node = node.next
    v.step(at="first, second = tmp1, tmp2", say=f"Both halves are used up. The list is now {order}.",
           marks={"list": {n: "done" for n in nodes}})
    return head  # the checker reads the rearranged list from head
