class Solution:
    def merge(self, intervals: list[list[int]]) -> list[list[int]]:
        intervals = sorted(intervals)  # by start, so overlapping intervals sit next to each other
        merged = [list(intervals[0])]
        for start, end in intervals[1:]:
            if start <= merged[-1][1]:  # overlaps the last merged interval
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])  # a gap: start a new merged interval
        return merged
