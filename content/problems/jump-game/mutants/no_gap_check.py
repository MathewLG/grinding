class Solution:
    def canJump(self, nums: list[int]) -> bool:
        reach = 0
        for i, step in enumerate(nums):  # bug: indices past reach can't be stood on, so they can't extend it
            reach = max(reach, i + step)
        return reach >= len(nums) - 1
