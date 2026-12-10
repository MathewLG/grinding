class Solution:
    def change(self, amount: int, coins: list[int]) -> int:
        def count(i, left):  # combinations using coins[i:]; walks every combination: exponential
            if left == 0:
                return 1
            if i == len(coins):
                return 0
            total = count(i + 1, left)  # no more of coins[i]
            if coins[i] <= left:
                total += count(i, left - coins[i])  # one more of coins[i]
            return total

        return count(0, amount)
