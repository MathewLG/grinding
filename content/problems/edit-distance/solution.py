class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]  # dp[i][j]: fewest edits turning word1[:i] into word2[:j]
        for i in range(m + 1):
            dp[i][0] = i  # delete all i letters
        for j in range(n + 1):
            dp[0][j] = j  # insert all j letters
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i - 1] == word2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]  # equal last letters need no edit
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j - 1],  # replace the last letter
                                       dp[i - 1][j],  # delete word1's last letter
                                       dp[i][j - 1])  # insert word2's last letter
        return dp[m][n]
