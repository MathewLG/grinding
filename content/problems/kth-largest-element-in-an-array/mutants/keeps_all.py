import heapq


class Solution:
    def findKthLargest(self, nums: list[int], k: int) -> int:
        heap = []  # a min-heap of the k largest values so far
        for x in nums:
            heapq.heappush(heap, x)
        return heap[0]  # the smallest of the k largest is the kth largest
