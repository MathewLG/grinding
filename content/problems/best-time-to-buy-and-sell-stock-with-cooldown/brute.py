class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        def best(day, holding, cooling):  # tries every action on every day: exponential
            if day == len(prices):
                return 0
            p = prices[day]
            wait = best(day + 1, holding, False)
            if holding:
                return max(wait, p + best(day + 1, False, True))
            if cooling:
                return wait
            return max(wait, -p + best(day + 1, True, False))

        return best(0, False, False)
