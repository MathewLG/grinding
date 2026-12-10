class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        best = hi = lo = nums[0]  # hi / lo: largest and smallest product of a subarray ending at the current index
        for x in nums[1:]:
            hi = max(x, hi * x)  # bug: without the smallest product, two negatives can't make a large positive
            best = max(best, hi)
        return best
