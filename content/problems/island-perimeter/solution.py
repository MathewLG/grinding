class Solution:
    def islandPerimeter(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        perimeter = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 0:
                    continue
                perimeter += 4  # a lone land cell has 4 edges
                if r > 0 and grid[r - 1][c] == 1:
                    perimeter -= 2  # shared with the cell above: neither side counts it
                if c > 0 and grid[r][c - 1] == 1:
                    perimeter -= 2  # shared with the cell to the left
        return perimeter
