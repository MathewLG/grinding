def visualize(v, head, k):
    if not head:
        v.step(at="return head  # nothing to rotate", say="An empty list stays empty.")
        return head
    nodes = []
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    n, tail = len(nodes), nodes[-1]
    v.step(at="n += 1", say=f"Walk to the end: the list has n = {n} nodes and its tail is {tail.val}.",
           pointers={"list": {"head": head, "tail": tail}})
    k0 = k
    k %= n
    v.step(at="k %= n", say=(f"Rotating by {k0} is the same as rotating by {k0} mod {n} = {k}." if k0 != k else f"Rotate right by k = {k}: the last {k} nodes move to the front."),
           pointers={"list": {"head": head, "tail": tail}}, vars={"k": k})
    if k == 0:
        v.step(at="return head  # a full turn changes nothing", say="k is 0 after the modulo: nothing moves.")
        return head
    new_tail = nodes[n - k - 1]
    new_head = new_tail.next
    v.step(at="new_tail = new_tail.next  # stop just before the last k nodes",
           say=f"The new tail is node {n - k} ({new_tail.val}), just before the last {k} nodes. Its next ({new_head.val}) becomes the new head.",
           pointers={"list": {"new_tail": new_tail, "new_head": new_head, "tail": tail}},
           marks={"list": {x: "active" for x in nodes[n - k:]}})
    new_tail.next = None
    tail.next = head
    vals = [x.val for x in nodes[n - k:]] + [x.val for x in nodes[:n - k]]
    v.step(at="tail.next = head  # the old tail now leads to the old head",
           say=f"Cut after {new_tail.val} and hook the old tail {tail.val} to the old head {head.val}. Result: {vals}.",
           pointers={"list": {"head": new_head}})
    return new_head
