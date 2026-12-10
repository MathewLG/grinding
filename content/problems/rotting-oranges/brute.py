class Solution:
    def orangesRotting(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        minutes = 0
        while True:  # simulate minute by minute, scanning the whole grid each time
            new = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 1 and any(
                0 <= r + dr < rows and 0 <= c + dc < cols and grid[r + dr][c + dc] == 2
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            if not new:
                break
            for r, c in new:
                grid[r][c] = 2
            minutes += 1
        return -1 if any(1 in row for row in grid) else minutes
