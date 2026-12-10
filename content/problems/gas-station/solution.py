class Solution:
    def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
        if sum(gas) < sum(cost):
            return -1  # not enough fuel in total: no start can work
        start = tank = 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:  # start can't reach i + 1, and neither can any station between them
                start = i + 1
                tank = 0
        return start
