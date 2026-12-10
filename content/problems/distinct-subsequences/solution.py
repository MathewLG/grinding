class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        ways = [1] + [0] * len(t)  # ways[j]: ways to pick t[:j] from the letters of s read so far; t[:0] one way
        for ch in s:
            for j in range(len(t), 0, -1):  # right to left, so this ch is used at most once in each subsequence
                if t[j - 1] == ch:
                    ways[j] += ways[j - 1]  # use ch as the j-th letter of t, after any way to pick t[:j - 1]
        return ways[len(t)]
