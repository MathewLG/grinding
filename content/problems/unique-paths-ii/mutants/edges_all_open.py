class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: list[list[int]]) -> int:
        rows, cols = len(obstacleGrid), len(obstacleGrid[0])
        ways = [[1] * cols if r == 0 else [1] + [0] * (cols - 1) for r in range(rows)]  # edges: one straight path each
        for r in range(rows):
            for c in range(cols):
                if obstacleGrid[r][c] == 1:
                    ways[r][c] = 0  # nobody can stand on an obstacle
                elif r > 0 and c > 0:
                    ways[r][c] = ways[r - 1][c] + ways[r][c - 1]
        return ways[-1][-1]
