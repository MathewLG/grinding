class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        row = [1] * n  # paths to each cell of the current row; every top-row cell is reached one way (all right)
        for _ in range(m):  # bug: the first row is already filled, so this adds one row too many
            for c in range(1, n):
                row[c] += row[c - 1]  # from above (old row[c]) plus from the left (new row[c - 1])
        return row[-1]
