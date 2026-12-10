class Solution:
    def minCostClimbingStairs(self, cost: list[int]) -> int:
        n = len(cost)
        i = 0 if cost[0] <= cost[1] else 1
        total = 0
        while True:  # bug: always hops to the cheaper of the next two steps, which can cost more later
            total += cost[i]
            if i + 2 >= n:  # the top is in reach
                return total
            i += 1 if cost[i + 1] <= cost[i + 2] else 2
