import heapq


class Solution:
    def findKthLargest(self, nums: list[int], k: int) -> int:
        heap = []  # a min-heap of the k largest values so far
        for x in set(nums):
            heapq.heappush(heap, x)
            if len(heap) > k:
                heapq.heappop(heap)  # the smallest of k + 1 values can't be the kth largest
        return heap[0]  # the smallest of the k largest is the kth largest
