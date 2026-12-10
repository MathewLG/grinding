class Solution:
    def merge(self, intervals: list[list[int]]) -> list[list[int]]:
        merged = [list(intervals[0])]  # bug: without sorting, overlapping intervals may be far apart
        for start, end in intervals[1:]:
            if start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return merged
