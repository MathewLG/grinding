class Solution:
    def numIslands(self, grid: list[list[str]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def island_of(r, c):  # flood fill from scratch, without remembering earlier fills
            seen = {(r, c)}
            stack = [(r, c)]
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return seen

        # count each island once: at its first cell in reading order
        return sum(1 for r in range(rows) for c in range(cols)
                   if grid[r][c] == "1" and min(island_of(r, c)) == (r, c))
