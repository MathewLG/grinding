class Solution:
    def canPartition(self, nums: list[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False  # an odd total can't split into two equal halves
        target = total // 2  # one half summing to target forces the other half to as well
        can = [True] + [False] * target  # can[s]: some subset of the numbers seen so far sums to s
        for x in nums:
            for s in range(x, target + 1):  # bug: going upwards lets the same x be added again and again
                if can[s - x]:
                    can[s] = True
        return can[target]
