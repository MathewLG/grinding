class Solution:
    def coinChange(self, coins: list[int], amount: int) -> int:
        count = 0
        for c in sorted(coins, reverse=True):  # bug: the largest coins first isn't always the fewest coins
            count += amount // c
            amount %= c
        return count if amount == 0 else -1
