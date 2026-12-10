class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n > 1:  # bug: when n reaches 1, that last 1 bit is never counted
            n &= n - 1
            count += 1
        return count
