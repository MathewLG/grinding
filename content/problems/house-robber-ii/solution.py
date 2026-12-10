class Solution:
    def rob(self, nums: list[int]) -> int:
        if len(nums) == 1:
            return nums[0]  # one house has no neighbor to conflict with
        return max(self.line(nums[1:]), self.line(nums[:-1]))  # first and last are neighbors: drop one of them

    def line(self, houses: list[int]) -> int:  # House Robber on a row
        prev, cur = 0, 0
        for x in houses:
            prev, cur = cur, max(cur, prev + x)
        return cur
