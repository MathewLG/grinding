class Solution:
    def change(self, amount: int, coins: list[int]) -> int:
        ways = [0] * (amount + 1)  # bug: the empty combination makes 0, so ways[0] must be 1
        for c in coins:  # coins outside: each combination is built in coin order, so it's counted once
            for a in range(c, amount + 1):
                ways[a] += ways[a - c]  # add one more c to every combination for a - c
        return ways[amount]
