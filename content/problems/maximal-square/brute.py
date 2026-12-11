class Solution:
    def maximalSquare(self, matrix: list[list[str]]) -> int:
        rows, cols = len(matrix), len(matrix[0])
        best = 0
        for r in range(rows):
            for c in range(cols):
                k = 1
                while r + k <= rows and c + k <= cols and all(
                        matrix[i][j] == "1" for i in range(r, r + k) for j in range(c, c + k)):  # re-check the whole square
                    best = max(best, k)
                    k += 1
        return best * best
