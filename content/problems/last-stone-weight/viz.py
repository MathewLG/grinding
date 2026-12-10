import heapq


def visualize(v, stones):
    v.array("stones", stones)
    heap = [-s for s in stones]
    heapq.heapify(heap)
    H = "heap (heaviest on top)"
    v.heap(H, heap, show=lambda x: -x)
    v.step(at="heapq.heapify(heap)", say="Each round smashes the two heaviest stones. A max-heap hands them over in O(log n); "
           "heapq is a min-heap, so it stores negated weights (drawn here as the real weights).", pointers={H: {"top": 0}})
    while len(heap) > 1:
        y = -heapq.heappop(heap)
        x = -heapq.heappop(heap)
        v.step(at="x = -heapq.heappop(heap)", say=f"Take the two heaviest: y = {y} and x = {x}.",
               pointers={H: {"top": 0}} if heap else None, vars={"y": y, "x": x})
        if y > x:
            heapq.heappush(heap, -(y - x))
            i = heap.index(-(y - x))
            v.step(at="heapq.heappush(heap, -(y - x))", say=f"{y} > {x}: the {x} is destroyed and a stone of {y} − {x} = {y - x} goes back.",
                   marks={H: {i: "insert"}}, vars={"y": y, "x": x})
        else:
            v.step(at="if y > x:", say=f"Both weigh {y}: both are destroyed, nothing goes back.",
                   pointers={H: {"top": 0}} if heap else None, vars={"y": y, "x": x})
    ans = -heap[0] if heap else 0
    v.step(at="return -heap[0] if heap else 0", say=(f"One stone is left, weighing {ans}." if heap else "No stones are left, so the answer is 0."),
           marks={H: {0: "done"}} if heap else None)
    return ans
