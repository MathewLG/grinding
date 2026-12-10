class Solution:
    def reverse(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        x = abs(x)  # reverse the digits of the magnitude; the sign goes back on at the end
        out = 0
        while x:
            x, d = divmod(x, 10)
            out = out * 10 + d  # move the last digit of x to the end of out
        out *= sign
        return out if -2**31 <= out <= 2**31 - 1 else 0  # outside the 32-bit range: return 0
