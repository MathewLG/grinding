class Solution:
    def candy(self, ratings: list[int]) -> int:
        n = len(ratings)
        candies = [1] * n  # everyone gets at least one
        for i in range(1, n):  # left to right: beat a lower-rated left neighbour
            if ratings[i] > ratings[i - 1]:
                candies[i] = candies[i - 1] + 1
        return sum(candies)
