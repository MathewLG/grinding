class Solution:
    def findMin(self, nums: List[int]) -> int:
        best = nums[0]
        for x in nums:
            best = min(best, x)
        return best
