import heapq


class Solution:
    def lastStoneWeight(self, stones: list[int]) -> int:
        heap = [-s for s in stones]  # heapq is a min-heap: store negatives so the heaviest comes out first
        heapq.heapify(heap)
        while len(heap) > 1:
            y = -heapq.heappop(heap)  # the heaviest stone
            x = -heapq.heappop(heap)  # the second heaviest
            if y > x:
                heapq.heappush(heap, -(y - x))  # x is destroyed; a stone of weight y - x goes back
        return -heap[0] if heap else 0  # one stone left, or none
