class Solution:
    def rob(self, nums: list[int]) -> int:
        prev, cur = 0, 0  # best loot from all houses but the last one, and from all houses so far
        for x in nums:
            prev, cur = cur, max(cur, prev + x)  # skip this house, or rob it on top of the best that avoids its neighbor
        return cur
