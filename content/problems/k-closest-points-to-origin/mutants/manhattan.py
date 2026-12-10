import heapq


class Solution:
    def kClosest(self, points: list[list[int]], k: int) -> list[list[int]]:
        heap = []  # a max-heap (negated distances) of the k closest points so far
        for x, y in points:
            d = abs(x) + abs(y)
            heapq.heappush(heap, (-d, x, y))
            if len(heap) > k:
                heapq.heappop(heap)  # evict the farthest of the k + 1
        return [[x, y] for _, x, y in heap]
