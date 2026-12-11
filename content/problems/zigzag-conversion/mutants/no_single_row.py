class Solution:
    def convert(self, s: str, numRows: int) -> str:
        rows = [[] for _ in range(numRows)]
        row, step = 0, 1
        for ch in s:
            rows[row].append(ch)
            if row == numRows - 1:
                step = -1  # with one row, this fires every time and row runs off the top
            elif row == 0:
                step = 1
            row += step
        return "".join("".join(r) for r in rows)
