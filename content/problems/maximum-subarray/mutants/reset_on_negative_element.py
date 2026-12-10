class Solution:
    def maxSubArray(self, nums: list[int]) -> int:
        best = cur = nums[0]
        for x in nums[1:]:
            cur = x if x < 0 or cur < 0 else cur + x  # bug: a negative element can be worth crossing
            best = max(best, cur)
        return best
