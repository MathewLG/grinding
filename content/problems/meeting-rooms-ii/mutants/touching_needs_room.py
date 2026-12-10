import heapq


class Solution:
    def minMeetingRooms(self, intervals: list[list[int]]) -> int:
        ends = []
        for start, end in sorted(intervals):
            if ends and ends[0] < start:  # bug: a room that frees at exactly start can be reused
                heapq.heappop(ends)
            heapq.heappush(ends, end)
        return len(ends)
