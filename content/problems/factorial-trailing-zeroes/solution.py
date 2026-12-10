class Solution:
    def trailingZeroes(self, n: int) -> int:
        count = 0
        power = 5
        while power <= n:
            count += n // power  # numbers up to n with at least this many factors of 5
            power *= 5
        return count
