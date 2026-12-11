class Solution:
    def maxPoints(self, points: list[list[int]]) -> int:
        best = 1
        for i, (x1, y1) in enumerate(points):
            count = {}
            for x2, y2 in points[i + 1:]:
                slope = (y2 - y1) / (x2 - x1)  # vertical lines divide by zero
                count[slope] = count.get(slope, 0) + 1
                best = max(best, count[slope] + 1)
        return best
