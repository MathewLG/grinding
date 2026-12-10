class Solution:
    def jump(self, nums: list[int]) -> int:
        i = jumps = 0
        while i < len(nums) - 1:  # bug: always taking the longest jump can land on a bad index
            if nums[i] == 0:
                return -1
            i += nums[i]
            jumps += 1
        return jumps
