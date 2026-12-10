class Solution:
    def subsetXORSum(self, nums: list[int]) -> int:
        def backtrack(i, x):  # x = XOR of the values taken so far among nums[:i]
            if i == len(nums):
                return x  # every element is decided: this subset adds its XOR total
            take = backtrack(i + 1, x ^ nums[i])  # choice 1: nums[i] joins the subset
            skip = backtrack(i + 1, x)  # choice 2: it doesn't
            return x + take + skip  # counts the partial subset too

        return backtrack(0, 0)
