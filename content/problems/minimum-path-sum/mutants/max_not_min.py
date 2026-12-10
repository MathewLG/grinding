class Solution:
    def minPathSum(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        best = [0] * cols  # best[c]: cheapest path from the top-left to (r, c), for the current row r
        for r in range(rows):
            for c in range(cols):
                if r == 0 and c == 0:
                    best[c] = grid[0][0]
                elif r == 0:
                    best[c] = best[c - 1] + grid[r][c]  # top row: only from the left
                elif c == 0:
                    best[c] = best[c] + grid[r][c]  # left column: only from above
                else:
                    best[c] = max(best[c], best[c - 1]) + grid[r][c]  # from above or from the left
        return best[-1]
