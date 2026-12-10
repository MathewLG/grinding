class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            n &= n - 1  # n - 1 flips the lowest 1 and the 0s below it, so the AND clears exactly that 1
            count += 1
        return count
