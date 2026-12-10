class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        best = run = 0
        for x in nums:
            run = run + 1 if x == 1 else 0
            best = max(best, run)
        return min(len(nums), best + k)
