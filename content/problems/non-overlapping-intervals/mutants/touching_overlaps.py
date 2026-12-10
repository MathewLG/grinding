class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        intervals = sorted(intervals, key=lambda iv: iv[1])
        removed = 0
        prev_end = intervals[0][1]
        for start, end in intervals[1:]:
            if start <= prev_end:  # bug: [1, 2] and [2, 3] only touch; they don't overlap
                removed += 1
            else:
                prev_end = end
        return removed
