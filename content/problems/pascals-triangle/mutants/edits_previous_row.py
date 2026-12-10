class Solution:
    def generate(self, numRows: int) -> list[list[int]]:
        rows = [[1]]
        for _ in range(numRows - 1):
            prev = rows[-1]
            row = prev  # reuse the row above and update it in place
            for j in range(len(prev) - 1, 0, -1):
                row[j] = prev[j - 1] + prev[j]  # the two numbers just above
            row.append(1)  # ...and ends with 1
            rows.append(row)
        return rows
