class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: list[list[int]]) -> int:
        cols = len(obstacleGrid[0])
        ways = [0] * cols  # ways[c]: paths from the top-left to (r, c), for the current row r
        ways[0] = 1  # one way to stand on the start (zeroed below if it's blocked)
        for row in obstacleGrid:
            for c in range(cols):
                if row[c] == 1:
                    ways[c] = 0  # nobody can stand on an obstacle
                elif c > 0:
                    ways[c] += ways[c - 1]  # from above (already in ways[c]) plus from the left
        return ways[-1]
