class Solution:
    def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
        counts = [(s.count("0"), s.count("1")) for s in strs]
        best = 0
        for mask in range(1 << len(strs)):  # every subset of the strings
            zeros = ones = size = 0
            for i, (z, o) in enumerate(counts):
                if mask >> i & 1:
                    zeros += z
                    ones += o
                    size += 1
            if zeros <= m and ones <= n:
                best = max(best, size)
        return best
