def visualize(v, nums1, nums2, k):
    v.array("nums1", nums1)
    v.array("nums2", nums2)
    heap = [(nums1[i] + nums2[0], i, 0) for i in range(min(k, len(nums1)))]
    heapq.heapify(heap)
    shown = v.heap("heap", [f"{s} ({nums1[i]},{nums2[j]})" for s, i, j in sorted(heap)])
    out = v.array("out", [])
    v.step(at="heap = [(nums1[i] + nums2[0], i, 0) for i in range(min(k, len(nums1)))]  # each row starts at column 0",
           say="Think of a grid: row i pairs nums1[i] with every nums2[j]. Both arrays are sorted, so each row's smallest pair is in column 0. Put those in a min-heap.")
    while heap and len(out) < k:
        s, i, j = heapq.heappop(heap)
        out.append([nums1[i], nums2[j]])
        if j + 1 < len(nums2):
            heapq.heappush(heap, (nums1[i] + nums2[j + 1], i, j + 1))
            nxt = f" Row {i}'s next candidate is ({nums1[i]}, {nums2[j + 1]}) with sum {nums1[i] + nums2[j + 1]}: push it."
        else:
            nxt = f" Row {i} has no more columns."
        shown[:] = [f"{t} ({nums1[a]},{nums2[b]})" for t, a, b in sorted(heap)]
        v.step(at="out.append([nums1[i], nums2[j]])",
               say=f"Pop the smallest sum {s}: pair ({nums1[i]}, {nums2[j]}).{nxt}",
               pointers={"nums1": {"i": i}, "nums2": {"j": j}}, marks={"out": {len(out) - 1: "insert"}})
    v.step(at="return out", say=f"The {len(out)} smallest pairs, found after {len(out)} pops instead of sorting all {len(nums1) * len(nums2)} pairs.")
    return [list(p) for p in out]
