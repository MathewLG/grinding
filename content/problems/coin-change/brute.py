class Solution:
    def coinChange(self, coins: list[int], amount: int) -> int:
        def best(a):  # fewest coins for a, recomputed from scratch every time
            if a == 0:
                return 0
            result = float("inf")
            for c in coins:
                if c <= a:
                    result = min(result, best(a - c) + 1)
            return result

        answer = best(amount)
        return -1 if answer == float("inf") else answer
