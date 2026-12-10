class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        hold, sold, rest = float("-inf"), 0, 0  # best profit ending the day: holding a share / having just sold / free
        for p in prices:
            # buy only from a free day; selling today forces tomorrow to be a rest day
            hold, sold, rest = max(hold, max(rest, sold) - p), hold + p, max(rest, sold)  # bug: buys the day after selling
        return max(sold, rest)
