class Solution:
    def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
        rows, cols = len(matrix), len(matrix[0])
        best = 0
        stack = [(r, c, 1) for r in range(rows) for c in range(cols)]
        while stack:  # follows every increasing path from every cell separately, with no memory
            r, c, length = stack.pop()
            best = max(best, length)
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] > matrix[r][c]:
                    stack.append((nr, nc, length + 1))
        return best
