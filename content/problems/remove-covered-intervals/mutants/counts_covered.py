class Solution:
    def removeCoveredIntervals(self, intervals: list[list[int]]) -> int:
        intervals = sorted(intervals, key=lambda iv: (iv[0], -iv[1]))  # by start; same start: longest first
        remaining = 0
        max_end = float("-inf")  # furthest end among the intervals seen so far
        for start, end in intervals:
            if end > max_end:  # not inside any earlier interval (they all start no later)
                max_end = end
            else:
                remaining += 1
        return remaining
