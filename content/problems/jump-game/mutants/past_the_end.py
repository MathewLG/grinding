class Solution:
    def canJump(self, nums: list[int]) -> bool:
        reach = 0
        for i, step in enumerate(nums):
            if i > reach:
                return False
            reach = max(reach, i + step)
        return reach >= len(nums)  # bug: landing exactly on the last index is enough
