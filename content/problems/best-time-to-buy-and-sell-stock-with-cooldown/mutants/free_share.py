class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        hold, sold, rest = 0, 0, 0  # bug: starting out holding a share for free  # best profit ending the day: holding a share / having just sold / free
        for p in prices:
            # buy only from a free day; selling today forces tomorrow to be a rest day
            hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
        return max(sold, rest)
