import heapq


def visualize(v, points, k):
    v.array("points", points)
    heap = []
    H = "heap (farthest kept point on top)"
    v.heap(H, heap, show=lambda t: -t[0])
    v.step(at="heap = []", say=f"Keep the {k} closest points seen so far in a max-heap keyed by squared distance, so the "
           "farthest of them is on top, ready to be evicted. Nodes show the squared distance x² + y².")
    for i, (x, y) in enumerate(points):
        d = x * x + y * y
        heapq.heappush(heap, (-d, x, y))
        j = heap.index((-d, x, y))
        v.step(at="heapq.heappush(heap, (-d, x, y))", say=f"({x}, {y}) has squared distance {x}² + {y}² = {d}. Push it.",
               pointers={"points": {"i": i}}, marks={H: {j: "insert"}}, vars={"d": d})
        if len(heap) > k:
            far = heapq.heappop(heap)
            v.step(at="heapq.heappop(heap)  # evict", say=f"{k + 1} points kept, one too many: evict the farthest, "
                   f"({far[1]}, {far[2]}) at {-far[0]}. At least {k} points are closer, so it can't be in the answer.",
                   pointers={"points": {"i": i}, H: {"top": 0}}, vars={"d": d})
    out = [[x, y] for _, x, y in heap]
    v.step(at="return [[x, y] for _, x, y in heap]", say=f"The heap now holds the {k} closest points: {out}.",
           marks={H: {j: "done" for j in range(len(heap))}})
    return out
