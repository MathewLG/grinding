class Solution:
    def climbStairs(self, n: int) -> int:
        prev, cur = 1, 1  # ways to reach step 0 and step 1
        for _ in range(2, n):  # bug: stops one step below the top
            prev, cur = cur, prev + cur  # step i is reached from i - 1 (one stair) or from i - 2 (two stairs)
        return cur
