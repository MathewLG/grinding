class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False  # every letter of s3 must come from exactly one of s1, s2
        ok = [[False] * (n + 1) for _ in range(m + 1)]  # ok[i][j]: s1[:i] and s2[:j] interleave into s3[:i + j]
        ok[0][0] = True
        for i in range(m + 1):
            for j in range(n + 1):
                if i > 0 and ok[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
                    ok[i][j] = True  # the last letter of s3[:i + j] came from s1
                if j > 0 and ok[i][j - 1] and s2[j - 1] == s3[i + j - 1]:
                    ok[i][j] = True  # or it came from s2
        return ok[m][n]
