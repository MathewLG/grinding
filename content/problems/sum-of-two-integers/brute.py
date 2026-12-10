class Solution:
    def getSum(self, a: int, b: int) -> int:
        result = a
        step = 1 if b > 0 else -1
        for _ in range(abs(b)):  # count up (or down) one unit at a time: O(|b|)
            result += step
        return result
