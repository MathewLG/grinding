class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n

        def power(k):
            if k == 0:
                return 1.0
            half = power(k // 2)
            return half * half  # bug: when k is odd, one more factor of x is missing

        return power(n)
