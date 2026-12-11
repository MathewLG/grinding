class Solution:
    def combinationSum4(self, nums: list[int], target: int) -> int:
        ways = [0] + [0] * target  # ways[t]: ordered sequences adding up to t; the empty one makes 0
        for t in range(1, target + 1):
            for x in nums:
                if x <= t:
                    ways[t] += ways[t - x]  # sequences ending in x: any sequence for t - x, then x
        return ways[target]
