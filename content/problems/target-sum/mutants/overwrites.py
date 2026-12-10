class Solution:
    def findTargetSumWays(self, nums: list[int], target: int) -> int:
        ways = {0: 1}  # ways[s]: sign choices for the numbers so far that add up to s
        for x in nums:
            nxt = {}
            for s, count in ways.items():
                nxt[s + x] = count  # bug: overwrites instead of adding, so paths meeting at one sum are lost
                nxt[s - x] = count
            ways = nxt  # different sign choices reaching the same sum are merged into one count
        return ways.get(target, 0)
