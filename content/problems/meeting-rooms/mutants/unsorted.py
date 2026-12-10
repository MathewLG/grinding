class Solution:
    def canAttendMeetings(self, intervals: list[list[int]]) -> bool:
        for i in range(1, len(intervals)):  # bug: without sorting, clashing meetings needn't be neighbours
            if intervals[i][0] < intervals[i - 1][1]:
                return False
        return True
