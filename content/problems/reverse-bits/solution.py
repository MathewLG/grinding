class Solution:
    def reverseBits(self, n: int) -> int:
        out = 0
        for _ in range(32):  # all 32 positions, leading zeros included
            out = (out << 1) | (n & 1)  # append n's lowest bit to the end of out
            n >>= 1
        return out
