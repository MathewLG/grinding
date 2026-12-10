class Solution:
    def getSum(self, a: int, b: int) -> int:
        for _ in range(100):  # bug: without a 32-bit mask, a negative carry keeps growing forever
            if not b:
                break
            a, b = a ^ b, (a & b) << 1
        return a
