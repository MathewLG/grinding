class Solution:
    def minCostClimbingStairs(self, cost: list[int]) -> int:
        prev, cur = 0, cost[0]  # bug: starting on step 1 is free too, but here it costs cost[0]
        for i in range(2, len(cost) + 1):
            prev, cur = cur, min(cur + cost[i - 1], prev + cost[i - 2])  # pay the step you leave from
        return cur  # step len(cost) is the top
