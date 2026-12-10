class Solution:
    def minMeetingRooms(self, intervals: list[list[int]]) -> int:
        best = 0
        for s, _ in intervals:  # the busiest moment is some meeting's start
            busy = 0
            for a, b in intervals:  # count the meetings running at time s: O(n²)
                if a <= s < b:
                    busy += 1
            best = max(best, busy)
        return best
