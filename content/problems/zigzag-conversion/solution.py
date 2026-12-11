class Solution:
    def convert(self, s: str, numRows: int) -> str:
        if numRows == 1 or numRows >= len(s):
            return s  # a single row (or a single column) reads back unchanged
        rows = [[] for _ in range(numRows)]
        row, step = 0, 1
        for ch in s:
            rows[row].append(ch)
            if row == 0:
                step = 1  # bounce off the top row: go down
            elif row == numRows - 1:
                step = -1  # bounce off the bottom row: go up
            row += step
        return "".join("".join(r) for r in rows)
