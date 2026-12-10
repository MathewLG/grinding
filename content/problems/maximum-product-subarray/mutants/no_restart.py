class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        best = hi = lo = nums[0]  # hi / lo: largest and smallest product of a subarray ending at the current index
        for x in nums[1:]:
            candidates = (hi * x, lo * x)  # bug: can't start fresh, so a 0 wipes out everything after it
            hi, lo = max(candidates), min(candidates)
            best = max(best, hi)
        return best
