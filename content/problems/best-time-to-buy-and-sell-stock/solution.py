class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        l = 0  # buy day: the cheapest day so far
        best = 0
        for r in range(1, len(prices)):
            if prices[r] < prices[l]:
                l = r  # a cheaper day to buy
            else:
                best = max(best, prices[r] - prices[l])
        return best
