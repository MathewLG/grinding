class Solution:
    def rob(self, nums: list[int]) -> int:
        return max(sum(nums[0::2]), sum(nums[1::2]))  # bug: the best plan can leave a gap of two houses
