class Solution:
    def generate(self, numRows: int) -> list[list[int]]:
        rows = [[1]]
        for _ in range(numRows - 1):
            prev = rows[-1]
            row = [1]  # every row starts with 1
            for j in range(1, len(prev)):
                row.append(prev[j - 1] + prev[j])  # the two numbers just above
            row.append(1)  # ...and ends with 1
            rows.append(row)
        return rows
