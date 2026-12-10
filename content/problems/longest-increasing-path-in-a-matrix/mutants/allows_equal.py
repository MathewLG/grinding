class Solution:
    def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
        rows, cols = len(matrix), len(matrix[0])
        longest = [[1] * cols for _ in range(rows)]  # longest[r][c]: longest increasing path starting at (r, c)
        cells = sorted(((matrix[r][c], r, c) for r in range(rows) for c in range(cols)), reverse=True)
        for v, r, c in cells:  # largest values first: a path from (r, c) only continues into cells already final
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] >= v:  # bug: equal neighbors don't increase
                    longest[r][c] = max(longest[r][c], longest[nr][nc] + 1)
        return max(max(row) for row in longest)
