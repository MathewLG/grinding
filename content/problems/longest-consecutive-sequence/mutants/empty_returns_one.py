class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        seen = set(nums)
        best = 1
        for x in seen:
            if x - 1 in seen:
                continue
            length = 1
            while x + length in seen:
                length += 1
            best = max(best, length)
        return best
