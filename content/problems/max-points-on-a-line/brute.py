class Solution:
    def maxPoints(self, points: list[list[int]]) -> int:
        n = len(points)
        best = min(n, 2)
        for i in range(n):
            for j in range(i + 1, n):
                (x1, y1), (x2, y2) = points[i], points[j]
                on_line = 0
                for x3, y3 in points:
                    if (x2 - x1) * (y3 - y1) == (y2 - y1) * (x3 - x1):  # cross product zero: collinear
                        on_line += 1
                best = max(best, on_line)
        return best
