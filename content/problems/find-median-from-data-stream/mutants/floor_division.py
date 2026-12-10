import heapq


class MedianFinder:
    def __init__(self):
        self.low = []  # max-heap (negated) of the smaller half
        self.high = []  # min-heap of the larger half

    def addNum(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))  # the largest of the low half moves up
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))  # rebalance: low keeps the extra one

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])  # odd count: the middle is the top of the low half
        return (-self.low[0] + self.high[0]) // 2  # even count: average the two middle values
