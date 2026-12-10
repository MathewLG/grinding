class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        for k in range(32):  # test all 32 positions, even the zeros
            if (n >> k) & 1:
                count += 1
        return count
