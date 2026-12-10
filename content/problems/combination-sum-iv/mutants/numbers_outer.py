class Solution:
    def combinationSum4(self, nums: list[int], target: int) -> int:
        ways = [1] + [0] * target  # ways[t]: ordered sequences adding up to t; the empty one makes 0
        for x in nums:  # one number at a time, like Coin Change II
            for t in range(x, target + 1):
                ways[t] += ways[t - x]  # sequences ending in x: any sequence for t - x, then x
        return ways[target]
