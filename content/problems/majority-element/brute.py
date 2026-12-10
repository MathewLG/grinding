class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        n = len(nums)
        for x in nums:
            if nums.count(x) > n // 2:
                return x
        return nums[0]
