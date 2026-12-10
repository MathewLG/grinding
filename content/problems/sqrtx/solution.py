class Solution:
    def mySqrt(self, x: int) -> int:
        l, r = 0, x  # the answer is in [l, r]
        while l < r:
            mid = (l + r + 1) // 2  # round up so the range always shrinks
            if mid * mid <= x:
                l = mid
            else:
                r = mid - 1
        return l
