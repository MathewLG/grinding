class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: list[list[int]]) -> int:
        rows, cols = len(obstacleGrid), len(obstacleGrid[0])

        def count(r, c):  # walks every path from (r, c) to the corner, one by one
            if r >= rows or c >= cols or obstacleGrid[r][c] == 1:
                return 0
            if (r, c) == (rows - 1, cols - 1):
                return 1
            return count(r + 1, c) + count(r, c + 1)

        return count(0, 0)
