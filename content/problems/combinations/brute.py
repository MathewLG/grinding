class Solution:
    def combine(self, n: int, k: int) -> list[list[int]]:
        out = []
        for mask in range(1 << n):  # every subset of 1..n, then keep those of size k
            if bin(mask).count("1") == k:
                out.append([x + 1 for x in range(n) if mask >> x & 1])
        return out
