class Solution:
    def missingNumber(self, nums: list[int]) -> int:
        acc = 0  # bug: indices only go up to n - 1, so n itself never gets XOR-ed in
        for i, x in enumerate(nums):
            acc ^= i ^ x
        return acc
