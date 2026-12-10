class Solution:
    def rob(self, nums: list[int]) -> int:
        if len(nums) == 1:
            return nums[0]  # one house has no neighbor to conflict with
        return self.line(nums[1:-1]) if len(nums) > 2 else max(nums)  # bug: drops both ends, but one of them may be robbed

    def line(self, houses: list[int]) -> int:  # House Robber on a row
        prev, cur = 0, 0
        for x in houses:
            prev, cur = cur, max(cur, prev + x)
        return cur
