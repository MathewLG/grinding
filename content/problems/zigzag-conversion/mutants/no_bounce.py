class Solution:
    def convert(self, s: str, numRows: int) -> str:
        if numRows == 1 or numRows >= len(s):
            return s
        rows = [[] for _ in range(numRows)]
        for i, ch in enumerate(s):
            rows[i % numRows].append(ch)  # wraps back to the top instead of climbing back up
        return "".join("".join(r) for r in rows)
