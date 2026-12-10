def visualize(v, lists):
    nodes, rows = [], {}
    for r, head in enumerate(lists):
        node = head
        while node:
            nodes.append(node)
            rows[id(node)] = r
            node = node.next
    dummy = ListNode()
    rows[id(dummy)] = len(lists)
    nodes.append(dummy)
    v.linked("lists (one per row; result on the last row)", nodes, rows=rows)
    L = "lists (one per row; result on the last row)"
    heap_view = v.array("heap (front values)", [])
    heap = []
    for i, node in enumerate(lists):
        if node:
            heappush(heap, (node.val, i, node))
    heap_view[:] = [x[0] for x in heap]
    tail = dummy
    v.step(at="heappush(heap, (node.val, i, node))  # i breaks",
           say=f"Put the front of each non-empty list into a min-heap: {sorted(x[0] for x in heap)}. The smallest front overall "
               "is always the next node of the answer, and the heap finds it in O(log k).",
           pointers={L: {"tail": tail}})
    while heap:
        val, i, node = heappop(heap)
        tail.next = node
        tail = node
        heap_view[:] = [x[0] for x in heap]
        v.step(at="_, i, node = heappop(heap)",
               say=f"Pop the smallest front: {val} from list #{i}. Link it after tail.",
               pointers={L: {"tail": tail}}, marks={L: {node: "insert"}})
        if node.next:
            heappush(heap, (node.next.val, i, node.next))
            heap_view[:] = [x[0] for x in heap]
            v.step(at="heappush(heap, (node.next.val, i, node.next))",
                   say=f"List #{i}'s next node ({node.next.val}) is its new front: push it.",
                   pointers={L: {"tail": tail}}, marks={L: {node.next: "active"}})
    v.step(at="return dummy.next",
           say="The heap is empty: every node has been linked in order. Return dummy.next." if dummy.next else
               "There were no nodes at all: return None.", pointers={L: {"head": dummy.next}})
    return dummy.next
