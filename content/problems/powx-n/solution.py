class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n  # x to the -n is (1 / x) to the n
        result = 1.0
        while n:
            if n & 1:  # this bit of n is set: the current power of x is part of the product
                result *= x
            x *= x  # x, x², x⁴, x⁸, …: one squaring per bit
            n >>= 1
        return result
