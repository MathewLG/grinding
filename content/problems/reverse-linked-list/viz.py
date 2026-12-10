def visualize(v, head):
    nodes = []
    node = head
    while node:
        nodes.append(node)
        node = node.next
    v.linked("list", nodes)
    vals = [n.val for n in nodes]
    prev, curr = None, head
    v.step(at="prev, curr = None, head",
           say=f"Reverse {vals}. `curr` walks the list; `prev` is the head of the part already reversed, empty for now (None)."
               if nodes else "The list is empty: there is nothing to reverse, so the answer is None.",
           pointers={"list": {"prev": None, "curr": curr}})
    while curr:
        nxt = curr.next
        v.step(at="nxt = curr.next  # save",
               say=f"Save `nxt` = {'the node ' + str(nxt.val) if nxt else 'None'} first: the next line overwrites curr.next, "
                   "and without nxt we'd lose the rest of the list.",
               pointers={"list": {"prev": prev, "curr": curr, "nxt": nxt}})
        curr.next = prev
        v.step(at="curr.next = prev  # point",
               say=f"Flip the arrow: node {curr.val} now points back to {'node ' + str(prev.val) if prev else 'None'}. "
                   f"The reversed part grew by one node.",
               pointers={"list": {"prev": prev, "curr": curr, "nxt": nxt}}, marks={"list": {curr: "insert"}})
        prev, curr = curr, nxt
        v.step(at="prev, curr = curr, nxt",
               say=f"Advance: prev = node {prev.val} (new head of the reversed part), curr = "
                   f"{'node ' + str(curr.val) if curr else 'None, so we are done'}.",
               pointers={"list": {"prev": prev, "curr": curr}})
    v.step(at="return prev", say=f"`curr` fell off the end, so `prev` is the old tail and the new head: {vals[::-1]}.",
           pointers={"list": {"prev": prev}})
    return prev
