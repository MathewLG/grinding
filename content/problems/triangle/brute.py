class Solution:
    def minimumTotal(self, triangle: list[list[int]]) -> int:
        def cheapest(r, j):  # tries every path below (r, j), recomputing shared parts
            if r == len(triangle) - 1:
                return triangle[r][j]
            return triangle[r][j] + min(cheapest(r + 1, j), cheapest(r + 1, j + 1))

        return cheapest(0, 0)
