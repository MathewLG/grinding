class Solution:
    def maxSubArray(self, nums: list[int]) -> int:
        best = cur = nums[0]  # cur: the best sum of a subarray ending at the current index
        for x in nums[1:]:
            cur = max(x, cur + x)  # extend the run, or start fresh at x if the run so far only hurts
            best = max(best, cur)
        return best
