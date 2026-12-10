class Solution:
    def findDuplicate(self, nums: list[int]) -> int:
        for v in range(1, len(nums)):  # O(n) candidates, O(n) count each
            if nums.count(v) > 1:
                return v
        return -1
