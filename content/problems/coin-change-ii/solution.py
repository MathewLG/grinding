class Solution:
    def change(self, amount: int, coins: list[int]) -> int:
        ways = [1] + [0] * amount  # ways[a]: combinations of the coins seen so far that make a; one way to make 0
        for c in coins:  # coins outside: each combination is built in coin order, so it's counted once
            for a in range(c, amount + 1):
                ways[a] += ways[a - c]  # add one more c to every combination for a - c
        return ways[amount]
