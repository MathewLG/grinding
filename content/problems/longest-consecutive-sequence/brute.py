class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        seen = set(nums)
        best = 0
        for x in nums:
            length = 1
            while x + length in seen:
                length += 1
            best = max(best, length)
        return best
