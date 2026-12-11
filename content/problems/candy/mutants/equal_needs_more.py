class Solution:
    def candy(self, ratings: list[int]) -> int:
        n = len(ratings)
        candies = [1] * n  # everyone gets at least one
        for i in range(1, n):  # left to right: beat a lower-rated left neighbour
            if ratings[i] >= ratings[i - 1]:
                candies[i] = candies[i - 1] + 1
        for i in range(n - 2, -1, -1):  # right to left: beat a lower-rated right neighbour too
            if ratings[i] > ratings[i + 1]:
                candies[i] = max(candies[i], candies[i + 1] + 1)  # keep what the left pass required
        return sum(candies)
