class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        profit = 0
        for i in range(1, len(prices) - 1):
            if prices[i] > prices[i - 1]:
                profit += prices[i] - prices[i - 1]  # hold through every rise; any longer trade is a sum of these
        return profit
