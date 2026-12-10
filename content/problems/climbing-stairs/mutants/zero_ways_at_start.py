class Solution:
    def climbStairs(self, n: int) -> int:
        prev, cur = 0, 1  # bug: there is one way to be at step 0 (do nothing), not zero
        for _ in range(2, n + 1):
            prev, cur = cur, prev + cur  # step i is reached from i - 1 (one stair) or from i - 2 (two stairs)
        return cur
