class Solution:
    def change(self, amount: int, coins: list[int]) -> int:
        ways = [1] + [0] * amount
        for a in range(1, amount + 1):  # bug: amounts outside counts orders, so 1 + 2 and 2 + 1 count twice
            for c in coins:
                if c <= a:
                    ways[a] += ways[a - c]
        return ways[amount]
