class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]  # dp[i][j]: LCS of text1[:i] and text2[:j]; empty prefixes give 0
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1  # the equal last letters can end the common subsequence
                # bug: on a mismatch dp[i][j] stays 0 instead of carrying the best so far
        return dp[m][n]
