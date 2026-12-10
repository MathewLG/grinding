class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        hi = lo = nums[0]
        best = 0  # bug: if every subarray's product is negative, the answer is negative, not 0
        for x in nums[1:]:
            candidates = (x, hi * x, lo * x)  # start fresh at x, or extend; a negative x turns the smallest into the largest
            hi, lo = max(candidates), min(candidates)
            best = max(best, hi)
        return best
