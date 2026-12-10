class Solution:
    def maxSubArray(self, nums: list[int]) -> int:
        best = cur = 0  # bug: an all-negative array still has to pick a (negative) subarray
        for x in nums:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
