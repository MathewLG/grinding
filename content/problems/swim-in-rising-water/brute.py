class Solution:
    def swimInWater(self, grid: list[list[int]]) -> int:
        n = len(grid)
        for t in range(grid[0][0], n * n):  # try every water level, lowest first: O(n²) searches
            seen = {(0, 0)}
            stack = [(0, 0)]
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and grid[nr][nc] <= t:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            if (n - 1, n - 1) in seen:
                return t
        return -1
