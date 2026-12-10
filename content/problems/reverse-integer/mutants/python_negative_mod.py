class Solution:
    def reverse(self, x: int) -> int:
        out = 0
        for _ in range(40):  # bug: Python's % and // round toward -infinity, so negatives never reach 0 cleanly
            if x == 0:
                break
            d = x % 10
            x //= 10
            out = out * 10 + d
        return out if -2**31 <= out <= 2**31 - 1 else 0
