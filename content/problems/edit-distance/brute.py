class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        def dist(i, j):  # three-way recursion with no memory: exponential
            if i == 0 or j == 0:
                return i + j
            if word1[i - 1] == word2[j - 1]:
                return dist(i - 1, j - 1)
            return 1 + min(dist(i - 1, j - 1), dist(i - 1, j), dist(i, j - 1))

        return dist(len(word1), len(word2))
