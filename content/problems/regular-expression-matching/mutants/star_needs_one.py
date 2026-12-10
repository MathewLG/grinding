class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        ok = [[False] * (n + 1) for _ in range(m + 1)]  # ok[i][j]: s[:i] is matched by p[:j]
        ok[0][0] = True
        for i in range(m + 1):
            for j in range(1, n + 1):
                if p[j - 1] == "*":
                    if i > 0 and p[j - 2] in (s[i - 1], "."):  # bug: x* may also match zero copies
                        ok[i][j] = ok[i - 1][j] or ok[i - 1][j - 2]
                elif i > 0 and p[j - 1] in (s[i - 1], "."):
                    ok[i][j] = ok[i - 1][j - 1]  # a letter or '.' matches exactly s[i - 1]
        return ok[m][n]
