class Solution:
    def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
        intervals = sorted(intervals)
        for i in range(1, len(intervals)):
            if intervals[i][0] <= intervals[i - 1][1]:  # bug: a meeting may start the moment the last one ends
                return False
        return True
