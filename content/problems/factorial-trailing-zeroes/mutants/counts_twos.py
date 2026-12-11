class Solution:
    def trailingZeroes(self, n: int) -> int:
        count = 0
        power = 2
        while power <= n:
            count += n // power
            power *= 2
        return count
