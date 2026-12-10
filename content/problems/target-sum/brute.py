class Solution:
    def findTargetSumWays(self, nums: list[int], target: int) -> int:
        def count(i, s):  # tries all 2ⁿ sign choices
            if i == len(nums):
                return 1 if s == target else 0
            return count(i + 1, s + nums[i]) + count(i + 1, s - nums[i])

        return count(0, 0)
