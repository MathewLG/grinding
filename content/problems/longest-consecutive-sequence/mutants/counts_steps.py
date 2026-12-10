class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        seen = set(nums)
        best = 0
        for x in seen:
            if x - 1 in seen:
                continue
            length = 0
            while x + length + 1 in seen:
                length += 1
            best = max(best, length)
        return best
