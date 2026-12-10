class Solution:
    def missingNumber(self, nums: list[int]) -> int:
        acc = len(nums)  # n is never an index, so start with it
        for i, x in enumerate(nums):
            acc ^= i ^ x  # each number in 0..n shows up twice (as an index and as a value) except the missing one
        return acc
