def visualize(v, head, k):
    dummy = ListNode(0, head)
    nodes = [dummy]
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    group_prev = dummy
    v.step(at="dummy = ListNode(0, head)",
           say=f"Reverse {[x.val for x in nodes[1:]]} in groups of {k}. A dummy node (value 0) sits before the first group, "
               "so every group has a node before it to reconnect.",
           pointers={"list": {"group_prev": group_prev}})
    while True:
        kth = group_prev
        for _ in range(k):
            kth = kth.next
            if not kth:
                v.step(at="return dummy.next  # fewer",
                       say=f"Fewer than {k} nodes remain after group_prev, so they stay in their original order. Done.",
                       pointers={"list": {"group_prev": group_prev}})
                return dummy.next
        group_next = kth.next
        members = []
        x = group_prev.next
        while x is not group_next:
            members.append(x)
            x = x.next
        v.step(at="group_next = kth.next",
               say=f"Next group: {[m.val for m in members]}. kth = {kth.val} is its last node; group_next "
                   f"({group_next.val if group_next else 'None'}) is where the rest of the list continues.",
               pointers={"list": {"group_prev": group_prev, "kth": kth, "group_next": group_next}},
               marks={"list": {m: "active" for m in members}})
        prev, curr = group_next, group_prev.next
        while curr is not group_next:
            nxt = curr.next
            curr.next = prev
            prev, curr = curr, nxt
        first = group_prev.next
        v.step(at="curr.next = prev",
               say=f"Reverse the group's arrows. Starting prev at group_next (not None) makes the group's old first node "
                   f"({first.val}) point onward to {group_next.val if group_next else 'None'}.",
               pointers={"list": {"group_prev": group_prev, "kth": kth}}, marks={"list": {m: "insert" for m in members}})
        group_prev.next = kth
        group_prev = first
        v.step(at="group_prev.next = kth",
               say=f"Reconnect: the node before the group now points to {kth.val}, the group's new first node. "
                   f"{first.val}, now the group's last node, becomes group_prev for the next group.",
               pointers={"list": {"group_prev": group_prev}}, marks={"list": {m: "done" for m in members}})
