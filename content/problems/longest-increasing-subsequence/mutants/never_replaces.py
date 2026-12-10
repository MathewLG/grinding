class Solution:
    def lengthOfLIS(self, nums: list[int]) -> int:
        tails = []
        for x in nums:
            if not tails or x > tails[-1]:  # bug: keeps the first increasing run it sees and never swaps in smaller values
                tails.append(x)
        return len(tails)
