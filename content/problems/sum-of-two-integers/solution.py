class Solution:
    def getSum(self, a: int, b: int) -> int:
        mask = 0xFFFFFFFF  # keep 32 bits, like a fixed-width integer
        a, b = a & mask, b & mask
        while b:
            a, b = (a ^ b) & mask, ((a & b) << 1) & mask  # XOR adds without carrying; AND shifted left is the carry
        return a if a <= 0x7FFFFFFF else ~(a ^ mask)  # top bit set means negative: convert back
