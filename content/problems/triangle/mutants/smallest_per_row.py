class Solution:
    def minimumTotal(self, triangle: list[list[int]]) -> int:
        return sum(min(row) for row in triangle)  # the smallest number of each row, connected or not
