def visualize(v, l1, l2):
    def chain(node):
        out = []
        while node:
            out.append(node)
            node = node.next
        return out
    a, b = chain(l1), chain(l2)
    dummy = ListNode()
    nodes = a + b + [dummy]
    rows = {id(x): 0 for x in a}
    rows.update({id(x): 1 for x in b})
    rows[id(dummy)] = 2
    v.linked("digits", nodes, rows=rows)
    num = lambda ds: "".join(str(x.val) for x in reversed(ds))
    tail, carry = dummy, 0
    v.step(at="carry = 0",
           say=f"The lists store {num(a)} and {num(b)} with the ones digit first, which is exactly the order we add "
               "by hand. Build the sum on the bottom row after a dummy node, carrying as we go.",
           pointers={"digits": {"l1": l1, "l2": l2, "tail": tail}}, vars={"carry": carry})
    while l1 or l2 or carry:
        x, y = (l1.val if l1 else 0), (l2.val if l2 else 0)
        total = x + y + carry
        old = carry
        carry = total // 10
        tail.next = ListNode(total % 10)
        nodes.append(tail.next)
        rows[id(tail.next)] = 2
        v.step(at="tail.next = ListNode(total % 10)",
               say=f"{x} + {y} + carry {old} = {total}: write {total % 10}"
                   + (f" and carry 1 to the next digit." if carry else ", no carry.")
                   + ("" if (l1 or l2) else " Both lists are finished, but the carry still needs its own digit."),
               pointers={"digits": {"l1": l1, "l2": l2, "tail": tail.next}}, marks={"digits": {tail.next: "insert"}},
               vars={"total": total, "carry": carry})
        tail = tail.next
        l1 = l1.next if l1 else None
        l2 = l2.next if l2 else None
    result = chain(dummy.next)
    v.step(at="return dummy.next", say=f"No digits and no carry left. The sum is {num(result)}, stored ones digit first.",
           pointers={"digits": {"head": dummy.next}}, marks={"digits": {x: "done" for x in result}})
    return dummy.next
