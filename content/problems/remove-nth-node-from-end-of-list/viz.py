def visualize(v, head, n):
    dummy = ListNode(0, head)
    nodes = [dummy]
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    vals = [x.val for x in nodes[1:]]
    left, right = dummy, head
    v.step(at="dummy = ListNode(0, head)",
           say=f"Remove the {n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'} node from the end of {vals}. "
               "A dummy node (value 0) in front means even the head has a node before it.",
           pointers={"list": {"left": left, "right": right}})
    for i in range(n):
        right = right.next
        v.step(at="right = right.next  # open", say=f"Move right ahead alone ({i + 1}/{n}) to open a gap of {n} nodes.",
               pointers={"list": {"left": left, "right": right}})
    while right:
        left = left.next
        right = right.next
        v.step(at="left = left.next",
               say="Slide both by one. The gap stays fixed, so when right falls off the end, left is just before the target.",
               pointers={"list": {"left": left, "right": right}})
    target = left.next
    left.next = left.next.next
    v.step(at="left.next = left.next.next",
           say=f"right is None. left.next is node {target.val}, the {n} from the end. Skip it: left.next = left.next.next.",
           pointers={"list": {"left": left}}, marks={"list": {target: "skip"}})
    v.step(at="return dummy.next", say=f"Return dummy.next: {[x.val for x in nodes[1:] if x is not target]}.",
           pointers={"list": {"head": dummy.next}})
    return dummy.next
