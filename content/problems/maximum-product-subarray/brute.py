class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):  # every subarray start, extended one element at a time: O(n²)
            product = 1
            for j in range(i, len(nums)):
                product *= nums[j]
                best = max(best, product)
        return best
