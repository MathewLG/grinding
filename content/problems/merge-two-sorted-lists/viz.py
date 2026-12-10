def _nodes(head):
    out = []
    while head:
        out.append(head)
        head = head.next
    return out


def visualize(v, list1, list2):
    a, b = _nodes(list1), _nodes(list2)
    dummy = ListNode()
    rows = {id(dummy): 0}
    rows.update({id(n): 1 for n in a})
    rows.update({id(n): 2 for n in b})
    v.linked("nodes", [dummy] + a + b, rows=rows)
    tail = dummy
    v.step(at="dummy = ListNode()",
           say=f"Merge list1 = {[n.val for n in a]} (middle row) and list2 = {[n.val for n in b]} (bottom row). A dummy node (top row, value 0) sits in front of "
               "the result, so attaching the first node works like attaching any other. `tail` is the result's last node.",
           pointers={"nodes": {"tail": tail, "list1": list1, "list2": list2}})
    while list1 and list2:
        if list1.val <= list2.val:
            tail.next = list1
            v.step(at="tail.next = list1  # take",
                   say=f"{list1.val} ≤ {list2.val}: the smaller head is list1's {list1.val}. Link it after tail.",
                   pointers={"nodes": {"tail": tail, "list1": list1, "list2": list2}}, marks={"nodes": {list1: "insert"}})
            list1 = list1.next
        else:
            tail.next = list2
            v.step(at="tail.next = list2",
                   say=f"{list2.val} < {list1.val}: take list2's {list2.val}. Link it after tail.",
                   pointers={"nodes": {"tail": tail, "list1": list1, "list2": list2}}, marks={"nodes": {list2: "insert"}})
            list2 = list2.next
        tail = tail.next
    rest = list1 or list2
    tail.next = rest
    v.step(at="tail.next = list1 or list2",
           say=("One list is used up. The other's remaining nodes are sorted and all ≥ everything merged so far, "
                f"so link them in one step (starting at {rest.val})." if rest else "Both lists are used up."),
           pointers={"nodes": {"tail": tail, "list1": list1, "list2": list2}}, marks={"nodes": {rest: "insert"} if rest else {}})
    merged = [n.val for n in _nodes(dummy.next)]
    v.step(at="return dummy.next", say=f"Skip the dummy: the merged list is {merged}.",
           pointers={"nodes": {"head": dummy.next}})
    return dummy.next
