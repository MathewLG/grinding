class Solution:
    def myPow(self, x: float, n: int) -> float:
        result = 1.0
        while n > 0:  # bug: a negative exponent means dividing, but the loop never runs
            if n & 1:
                result *= x
            x *= x
            n >>= 1
        return result
