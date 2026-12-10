class Solution:
    def countBits(self, n: int) -> list[int]:
        bits = [0] * (n + 1)
        for i in range(1, n + 1):
            bits[i] = bits[i - 1] + (i & 1)  # bug: i - 1 isn't i with its last bit dropped; i >> 1 is
        return bits
