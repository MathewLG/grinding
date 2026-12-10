class Solution:
    def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
        intervals = sorted(intervals)  # by start: a clash, if any, shows up between neighbours
        for i in range(1, len(intervals)):
            if intervals[i][0] < intervals[i - 1][1]:  # starts before the previous meeting ends
                return False
        return True
