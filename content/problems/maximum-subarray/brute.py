class Solution:
    def maxSubArray(self, nums: list[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):  # every start
            total = 0
            for j in range(i, len(nums)):  # every end: O(n²)
                total += nums[j]
                best = max(best, total)
        return best
