class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        if nums[0] > nums[1]:
            return 0
        return len(nums) - 1
