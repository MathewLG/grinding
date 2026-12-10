class Solution:
    def minCostClimbingStairs(self, cost: list[int]) -> int:
        prev, cur = 0, 0  # cheapest way to stand on step 0 and on step 1: both are free starting points
        for i in range(2, len(cost) + 1):
            prev, cur = cur, min(cur + cost[i - 1], prev + cost[i - 2])  # pay the step you leave from
        return cur  # step len(cost) is the top
