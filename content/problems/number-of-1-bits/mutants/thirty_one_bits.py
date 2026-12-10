class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        for k in range(31):  # bug: bit 31 is part of a 32-bit value too
            if (n >> k) & 1:
                count += 1
        return count
