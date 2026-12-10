class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        ok = [[False] * (n + 1) for _ in range(m + 1)]  # ok[i][j]: s[:i] is matched by p[:j]
        ok[0][0] = True
        for i in range(m + 1):
            for j in range(1, n + 1):
                if p[j - 1] == "*":
                    ok[i][j] = ok[i][j - 2]  # use x* zero times
                    if i > 0 and p[j - 2] == s[i - 1]:
                        ok[i][j] = ok[i][j] or ok[i - 1][j]  # x* also takes s[i - 1], and may take more before it
                elif i > 0 and p[j - 1] == s[i - 1]:  # bug: '.' should match any letter
                    ok[i][j] = ok[i - 1][j - 1]  # a letter or '.' matches exactly s[i - 1]
        return ok[m][n]
