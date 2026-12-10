class Solution:
    def minPathSum(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        r = c = 0
        total = grid[0][0]
        while (r, c) != (rows - 1, cols - 1):
            if r == rows - 1 or (c + 1 < cols and grid[r][c + 1] <= grid[r + 1][c]):
                c += 1  # step to the cheaper neighbour right now
            else:
                r += 1
            total += grid[r][c]
        return total
