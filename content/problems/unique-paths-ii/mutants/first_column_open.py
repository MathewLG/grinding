class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: list[list[int]]) -> int:
        cols = len(obstacleGrid[0])
        ways = [0] * cols  # ways[c]: paths from the top-left to (r, c), for the current row r
        ways[0] = 1  # one way to stand on the start
        for row in obstacleGrid:
            for c in range(1, cols):  # column 0 keeps its single straight path
                if row[c] == 1:
                    ways[c] = 0  # nobody can stand on an obstacle
                else:
                    ways[c] += ways[c - 1]  # from above (already in ways[c]) plus from the left
        return ways[-1]
