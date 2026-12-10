class Solution:
    def jump(self, nums: list[int]) -> int:
        jumps = 0
        end = far = 0
        for i in range(len(nums)):  # bug: reaching the last index ends the trip; no jump out of it
            far = max(far, i + nums[i])
            if i == end:
                jumps += 1
                end = far
        return jumps
