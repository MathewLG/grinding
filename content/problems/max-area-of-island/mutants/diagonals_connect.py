class Solution:
    def maxAreaOfIsland(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        best = 0

        def area(r, c):  # erase the island containing (r, c) and return how many cells it had
            grid[r][c] = 0
            stack = [(r, c)]
            size = 1  # the starting cell
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1), (r + 1, c + 1), (r - 1, c - 1), (r + 1, c - 1), (r - 1, c + 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                        grid[nr][nc] = 0  # mark when pushing, so each cell is counted once
                        size += 1
                        stack.append((nr, nc))
            return size

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    best = max(best, area(r, c))  # a new island: keep the largest size
        return best
