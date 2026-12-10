class Solution:
    def insert(self, intervals: list[list[int]], newInterval: list[int]) -> list[list[int]]:
        out = []
        start, end = newInterval
        i, n = 0, len(intervals)
        while i < n and intervals[i][1] < start:  # ends before the new one starts: keep it as is
            out.append(intervals[i])
            i += 1
        while i < n and intervals[i][0] <= end:  # overlaps the new one: absorb it
            start = min(start, intervals[i][0])
            end = max(end, intervals[i][1])
            i += 1
        out.append([start, end])
        out.extend(intervals[i:])  # starts after the new one ends: keep the rest as is
        return out
