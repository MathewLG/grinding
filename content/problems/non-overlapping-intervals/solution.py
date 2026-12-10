class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        intervals = sorted(intervals, key=lambda iv: iv[1])  # by end: the one that ends first leaves the most room
        removed = 0
        prev_end = intervals[0][1]  # end of the last interval we kept
        for start, end in intervals[1:]:
            if start < prev_end:  # overlaps the last kept one, which ends no later: drop this one
                removed += 1
            else:
                prev_end = end  # no overlap (touching is fine): keep it
        return removed
