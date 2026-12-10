class Solution:
    def reverse(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        x = abs(x)
        out = 0
        while x:
            x, d = divmod(x, 10)
            out = out * 10 + d
        return out * sign  # bug: the reversed number may not fit in 32 bits
