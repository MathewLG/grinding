class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        ways = [1] + [0] * len(t)  # ways[j]: ways to pick t[:j] from the letters of s read so far; t[:0] one way
        for ch in s:
            for j in range(1, len(t) + 1):  # bug: left to right lets one letter of s fill two positions of t
                if t[j - 1] == ch:
                    ways[j] += ways[j - 1]  # use ch as the j-th letter of t, after any way to pick t[:j - 1]
        return ways[len(t)]
