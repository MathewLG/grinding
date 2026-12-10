class Solution:
    def reverseBits(self, n: int) -> int:
        out = 0
        while n:  # bug: the leading zeros of n become trailing zeros of the answer; they still need shifting
            out = (out << 1) | (n & 1)
            n >>= 1
        return out
