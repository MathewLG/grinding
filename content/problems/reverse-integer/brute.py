class Solution:
    def reverse(self, x: int) -> int:
        out = int(str(abs(x))[::-1]) * (-1 if x < 0 else 1)  # reverse the decimal string
        return out if -2**31 <= out <= 2**31 - 1 else 0
