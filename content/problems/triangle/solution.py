class Solution:
    def minimumTotal(self, triangle: list[list[int]]) -> int:
        best = triangle[-1][:]  # best[j]: cheapest path from row r, position j, down to the bottom
        for r in range(len(triangle) - 2, -1, -1):  # from the second-to-last row up to the top
            for j in range(r + 1):
                best[j] = triangle[r][j] + min(best[j], best[j + 1])  # step to the cheaper of the two below
        return best[0]
