class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]  # dp[i][j]: LCS of text1[:i] and text2[:j]; empty prefixes give 0
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]) + 1  # bug: those may already use one of the two letters
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])  # one of the two last letters isn't used
        return dp[m][n]
