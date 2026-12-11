class Solution:
    def removeCoveredIntervals(self, intervals: list[list[int]]) -> int:
        intervals = sorted(intervals)  # by start, then by end
        remaining = 0
        max_end = float("-inf")  # furthest end among the intervals seen so far
        for start, end in intervals:
            if end > max_end:  # not inside any earlier interval (they all start no later)
                remaining += 1
                max_end = end
        return remaining
