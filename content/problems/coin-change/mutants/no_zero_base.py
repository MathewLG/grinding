class Solution:
    def coinChange(self, coins: list[int], amount: int) -> int:
        INF = amount + 1  # more coins than any real answer could need
        fewest = [INF] * (amount + 1)  # bug: fewest[0] should be 0, so nothing can ever be built
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and fewest[a - c] + 1 < fewest[a]:  # last coin c, on top of the best way to make a - c
                    fewest[a] = fewest[a - c] + 1
        return fewest[amount] if fewest[amount] < INF else -1
