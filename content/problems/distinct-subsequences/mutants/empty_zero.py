class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        ways = [0] * (len(t) + 1)  # bug: the empty prefix of t can be picked one way, so ways[0] must be 1
        for ch in s:
            for j in range(len(t), 0, -1):  # right to left, so this ch is used at most once in each subsequence
                if t[j - 1] == ch:
                    ways[j] += ways[j - 1]  # use ch as the j-th letter of t, after any way to pick t[:j - 1]
        return ways[len(t)]
