class Solution:
    def lengthOfLIS(self, nums: list[int]) -> int:
        best = run = 1
        for i in range(1, len(nums)):  # bug: a subsequence may skip elements; this only counts adjacent increases
            run = run + 1 if nums[i] > nums[i - 1] else 1
            best = max(best, run)
        return best
