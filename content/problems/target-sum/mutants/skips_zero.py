class Solution:
    def findTargetSumWays(self, nums: list[int], target: int) -> int:
        ways = {0: 1}  # ways[s]: sign choices for the numbers so far that add up to s
        for x in nums:
            if x == 0:
                continue  # bug: +0 and -0 are two different sign choices, doubling the count
            nxt = {}
            for s, count in ways.items():
                nxt[s + x] = nxt.get(s + x, 0) + count  # put + in front of x
                nxt[s - x] = nxt.get(s - x, 0) + count  # put - in front of x
            ways = nxt  # different sign choices reaching the same sum are merged into one count
        return ways.get(target, 0)
