class Solution:
    def minCostConnectPoints(self, points: list[list[int]]) -> int:
        n = len(points)
        total = 0
        for i in range(1, n):  # bug: links each point to its nearest earlier point, which isn't a minimum tree
            xi, yi = points[i]
            total += min(abs(xi - points[j][0]) + abs(yi - points[j][1]) for j in range(i))
        return total
