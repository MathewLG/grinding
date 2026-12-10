class Solution:
    def removeCoveredIntervals(self, intervals: list[list[int]]) -> int:
        remaining = 0
        for i, (a, b) in enumerate(intervals):  # compare every pair
            covered = any(j != i and c <= a and b <= d for j, (c, d) in enumerate(intervals))
            if not covered:
                remaining += 1
        return remaining
