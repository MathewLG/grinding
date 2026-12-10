class Solution:
    def minPathSum(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def cheapest(r, c):  # every path from (r, c) to the bottom-right, recomputed each time
            if r == rows - 1 and c == cols - 1:
                return grid[r][c]
            options = []
            if r + 1 < rows:
                options.append(cheapest(r + 1, c))
            if c + 1 < cols:
                options.append(cheapest(r, c + 1))
            return grid[r][c] + min(options)

        return cheapest(0, 0)
