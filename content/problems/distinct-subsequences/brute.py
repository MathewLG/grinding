class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        def count(i, j):  # ways to pick t[j:] from s[i:], recomputed again and again
            if j == len(t):
                return 1
            if len(s) - i < len(t) - j:
                return 0
            total = count(i + 1, j)  # skip s[i]
            if s[i] == t[j]:
                total += count(i + 1, j + 1)  # use s[i]
            return total

        return count(0, 0)
