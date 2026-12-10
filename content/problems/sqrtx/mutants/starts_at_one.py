class Solution:
    def mySqrt(self, x: int) -> int:
        l, r = 1, x
        while l < r:
            mid = (l + r + 1) // 2
            if mid * mid <= x:
                l = mid
            else:
                r = mid - 1
        return l
