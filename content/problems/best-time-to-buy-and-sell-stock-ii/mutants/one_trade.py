class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        best, low = 0, prices[0]
        for p in prices:  # a single buy and a single sell
            low = min(low, p)
            best = max(best, p - low)
        return best
