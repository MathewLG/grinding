class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        acc = 0
        for x in nums:
            acc ^= x  # pairs cancel (x ^ x = 0), and order doesn't matter, so only the single one survives
        return acc
