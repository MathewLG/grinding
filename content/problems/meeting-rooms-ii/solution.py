import heapq


class Solution:
    def minMeetingRooms(self, intervals: list[list[int]]) -> int:
        ends = []  # min-heap of end times: one entry per room in use
        for start, end in sorted(intervals):  # meetings in the order they begin
            if ends and ends[0] <= start:  # the room that frees up first is free by now: reuse it
                heapq.heappop(ends)
            heapq.heappush(ends, end)
        return len(ends)  # rooms are never given back, so this is the most ever needed at once
