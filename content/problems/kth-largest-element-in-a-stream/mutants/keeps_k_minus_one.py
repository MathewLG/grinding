import heapq


class KthLargest:
    def __init__(self, k: int, nums: list[int]):
        self.k = k
        self.heap = list(nums)  # a min-heap holding the k largest values seen so far
        heapq.heapify(self.heap)
        while len(self.heap) > k:
            heapq.heappop(self.heap)  # drop the smallest until only k remain

    def add(self, val: int) -> int:
        heapq.heappush(self.heap, val)
        if len(self.heap) >= self.k:
            heapq.heappop(self.heap)  # the smallest of k + 1 values can never be the kth largest again
        return self.heap[0]  # the smallest of the k largest is the kth largest
