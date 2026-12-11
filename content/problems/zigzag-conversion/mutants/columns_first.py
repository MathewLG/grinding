class Solution:
    def convert(self, s: str, numRows: int) -> str:
        if numRows == 1 or numRows >= len(s):
            return s
        cols = []
        row, step = 0, 1
        for ch in s:
            if row == 0:
                cols.append([])
                step = 1
            elif row == numRows - 1:
                step = -1
            cols[-1].append(ch)
            row += step
        return "".join("".join(c) for c in cols)
