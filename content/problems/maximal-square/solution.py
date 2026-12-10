class Solution:
    def maximalSquare(self, matrix: list[list[str]]) -> int:
        cols = len(matrix[0])
        side = [0] * (cols + 1)  # side[c + 1]: biggest all-1 square with bottom-right corner (r, c), current row r
        best = 0
        for row in matrix:
            diag = 0  # the previous row's value up-left of the current cell
            for c in range(cols):
                up = side[c + 1]  # still the previous row's value
                if row[c] == "1":
                    side[c + 1] = 1 + min(up, side[c], diag)  # limited by the squares above, left and up-left
                    best = max(best, side[c + 1])
                else:
                    side[c + 1] = 0  # a 0 can't be a square's corner
                diag = up
        return best * best
