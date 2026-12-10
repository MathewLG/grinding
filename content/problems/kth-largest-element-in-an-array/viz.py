import heapq


def visualize(v, nums, k):
    v.array("nums", nums)
    heap = []
    H = "heap (min at the top)"
    v.heap(H, heap)
    v.step(at="heap = []", say=f"Keep the {k} largest values seen so far in a min-heap: its top is the smallest of them, "
           f"which is the {k}th largest, and also the first to go when something bigger arrives.")
    for i, x in enumerate(nums):
        heapq.heappush(heap, x)
        j = heap.index(x)
        v.step(at="heapq.heappush(heap, x)", say=f"Push nums[{i}] = {x}.", pointers={"nums": {"i": i}},
               marks={H: {j: "insert"}}, vars={"x": x})
        if len(heap) > k:
            y = heapq.heappop(heap)
            v.step(at="heapq.heappop(heap)  # the smallest", say=f"{k + 1} values kept: pop the smallest, {y}. "
                   f"At least {k} values are ≥ it, so it can't be the {k}th largest.",
                   pointers={"nums": {"i": i}, H: {"top": 0}}, vars={"x": x})
    v.step(at="return heap[0]", say=f"The heap holds the {k} largest values; its top, {heap[0]}, is the {k}th largest.",
           pointers={H: {"top": 0}}, marks={H: {0: "hit"}})
    return heap[0]
