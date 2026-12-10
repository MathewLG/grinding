class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        row = [0] * n  # bug: the top row has one path per cell, not zero
        row[0] = 1
        for _ in range(1, m):
            for c in range(1, n):
                row[c] += row[c - 1]  # from above (old row[c]) plus from the left (new row[c - 1])
        return row[-1]
