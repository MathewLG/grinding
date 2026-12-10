def visualize(v, head):
    nodes, seen = [], set()
    node = head
    while node and id(node) not in seen:
        seen.add(id(node))
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    slow = fast = head
    v.step(at="slow = fast = head",
           say="Both pointers start at the head. slow moves 1 node per step, fast moves 2. If the list ends, fast hits the "
               "end first. If it loops, fast eventually comes round and lands on slow." if nodes else "Empty list: no loop.",
           pointers={"list": {"slow": slow, "fast": fast}})
    step = 0
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        step += 1
        if slow is fast:
            v.step(at="return True  # fast lapped",
                   say=f"After {step} step(s) fast and slow are on the same node ({slow.val}). Two pointers moving at different "
                       "speeds can only meet if fast went round a loop: there is a cycle.",
                   pointers={"list": {"slow": slow, "fast": fast}}, marks={"list": {slow: "match"}})
            return True
        v.step(at="fast = fast.next.next",
               say=f"Step {step}: slow moves to {slow.val}, fast jumps two nodes to "
                   + (f"{fast.val}." if fast else "the end (None)."),
               pointers={"list": {"slow": slow, "fast": fast}})
    v.step(at="return False  # fast reached",
           say="fast reached the end of the list (None), so the list has an end: no cycle.",
           pointers={"list": {"slow": slow, "fast": fast}})
    return False
