import heapq


class Solution:
    def lastStoneWeight(self, stones: list[int]) -> int:
        heap = [s for s in stones]  # heapq is a min-heap
        heapq.heapify(heap)
        while len(heap) > 1:
            y = -heapq.heappop(heap)
            x = -heapq.heappop(heap)  # the second heaviest
            if y > x:
                heapq.heappush(heap, -(y - x))  # x is destroyed; a stone of weight y - x goes back
        return -heap[0] if heap else 0  # one stone left, or none
