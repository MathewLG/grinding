class Solution:
    def canJump(self, nums: list[int]) -> bool:
        reach = 0  # the farthest index we know we can stand on
        for i, step in enumerate(nums):
            if i > reach:
                return False  # a gap: no earlier index can jump this far
            reach = max(reach, i + step)  # from i we can land anywhere up to i + step
        return True
