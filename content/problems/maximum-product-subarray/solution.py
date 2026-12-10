class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        best = hi = lo = nums[0]  # hi / lo: largest and smallest product of a subarray ending at the current index
        for x in nums[1:]:
            candidates = (x, hi * x, lo * x)  # start fresh at x, or extend; a negative x turns the smallest into the largest
            hi, lo = max(candidates), min(candidates)
            best = max(best, hi)
        return best
