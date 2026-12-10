import heapq


class Solution:
    def minMeetingRooms(self, intervals: list[list[int]]) -> int:
        ends = []
        for start, end in intervals:  # bug: out of order, a later meeting can't reuse a room freed "in the future"
            if ends and ends[0] <= start:
                heapq.heappop(ends)
            heapq.heappush(ends, end)
        return len(ends)
