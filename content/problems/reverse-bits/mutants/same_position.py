class Solution:
    def reverseBits(self, n: int) -> int:
        out = 0
        for k in range(32):
            out |= (n & 1) << k  # bug: bit k goes back to position k, not 31 - k
            n >>= 1
        return out
