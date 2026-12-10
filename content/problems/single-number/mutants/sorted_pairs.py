class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        nums = sorted(nums)
        for i in range(0, len(nums) - 1, 2):
            if nums[i] != nums[i + 1]:
                return nums[i]
        return nums[0]  # bug: if no pair broke, the single value is the last one, not the first
