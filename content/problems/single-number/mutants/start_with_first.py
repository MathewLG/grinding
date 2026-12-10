class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        acc = nums[0]
        for x in nums:  # bug: nums[0] is XOR-ed in twice, so it cancels itself out
            acc ^= x
        return acc
