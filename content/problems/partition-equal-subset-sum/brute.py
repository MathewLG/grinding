class Solution:
    def canPartition(self, nums: list[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False

        def can(i, left):  # take or skip each number: up to 2ⁿ paths
            if left == 0:
                return True
            if i == len(nums):
                return False
            return (nums[i] <= left and can(i + 1, left - nums[i])) or can(i + 1, left)

        return can(0, total // 2)
