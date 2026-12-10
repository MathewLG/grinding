class Solution:
    def numSquares(self, n: int) -> int:
        count = 0
        while n > 0:
            j = 1
            while (j + 1) * (j + 1) <= n:
                j += 1
            n -= j * j  # always take the largest square that fits
            count += 1
        return count
