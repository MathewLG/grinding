class Solution:
    def setZeroes(self, matrix: list[list[int]]) -> None:
        rows, cols = len(matrix), len(matrix[0])
        for r in range(rows):
            for c in range(cols):
                if matrix[r][c] == 0:  # bug: zeros written here are later mistaken for original zeros
                    for k in range(cols):
                        matrix[r][k] = 0
                    for k in range(rows):
                        matrix[k][c] = 0
