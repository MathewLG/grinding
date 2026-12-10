class Solution:
    def reverseBits(self, n: int) -> int:
        return int(format(n, "032b")[::-1], 2)  # write it as a 32-character string, reverse, parse
