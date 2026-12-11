class Solution:
    def minimumTotal(self, triangle: list[list[int]]) -> int:
        total, j = triangle[0][0], 0
        for r in range(1, len(triangle)):
            if triangle[r][j + 1] < triangle[r][j]:
                j += 1  # always step to the smaller number just below
            total += triangle[r][j]
        return total
