class Solution:
    def setZeroes(self, matrix: list[list[int]]) -> None:
        rows, cols = len(matrix), len(matrix[0])
        zeros = [(r, c) for r in range(rows) for c in range(cols) if matrix[r][c] == 0]  # O(m · n) extra space
        for r, c in zeros:  # wipe the whole row and column of every zero: O(z · (m + n))
            for k in range(cols):
                matrix[r][k] = 0
            for k in range(rows):
                matrix[k][c] = 0
