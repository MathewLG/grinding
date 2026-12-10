import heapq


def visualize(v, ops, args):
    k, nums = args[0]
    heap = list(nums)
    v.heap("heap (min at the top)", heap)
    H = "heap (min at the top)"
    out = [None]
    heapq.heapify(heap)
    v.step(at="heapq.heapify(self.heap)", say=f"Keep a min-heap of the {k} largest values. Start from nums = {nums}, arranged "
           "as a heap: the smallest value sits at the top.", pointers={H: {"top": 0}} if heap else None)
    while len(heap) > k:
        x = heapq.heappop(heap)
        v.step(at="heapq.heappop(self.heap)  # drop the smallest until", say=f"{len(heap) + 1} values but we only keep {k}: "
               f"drop the smallest, {x}. It is smaller than {k} others, so it can never be the {k}th largest.",
               pointers={H: {"top": 0}} if heap else None)
    for op, a in zip(ops[1:], args[1:]):
        val = a[0]
        heapq.heappush(heap, val)
        i = heap.index(val)
        v.step(at="heapq.heappush(self.heap, val)", say=f"add({val}): push it; it bubbles up while it is smaller than its parent.",
               marks={H: {i: "insert"}}, vars={"val": val})
        if len(heap) > k:
            x = heapq.heappop(heap)
            v.step(at="heapq.heappop(self.heap)  # the smallest of k + 1", say=f"Now {k + 1} values: pop the smallest, {x}.",
                   pointers={H: {"top": 0}}, vars={"val": val})
        v.step(at="return self.heap[0]", say=f"The top, {heap[0]}, is the smallest of the {k} largest values: the {k}th largest.",
               pointers={H: {"top": 0}}, marks={H: {0: "hit"}}, vars={"val": val})
        out.append(heap[0])
    return out
