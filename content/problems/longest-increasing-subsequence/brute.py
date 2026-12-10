class Solution:
    def lengthOfLIS(self, nums: list[int]) -> int:
        longest = [1] * len(nums)  # longest[i]: longest increasing subsequence ending at i
        for i in range(len(nums)):  # O(n²): look back at every earlier element
            for j in range(i):
                if nums[j] < nums[i]:
                    longest[i] = max(longest[i], longest[j] + 1)
        return max(longest)
