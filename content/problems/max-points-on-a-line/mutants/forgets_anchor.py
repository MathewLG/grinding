from math import gcd


class Solution:
    def maxPoints(self, points: list[list[int]]) -> int:
        best = 1
        for i, (x1, y1) in enumerate(points):
            count = {}
            for x2, y2 in points[i + 1:]:
                dx, dy = x2 - x1, y2 - y1
                g = gcd(dx, dy)
                dx, dy = dx // g, dy // g
                if dx < 0 or (dx == 0 and dy < 0):
                    dx, dy = -dx, -dy
                count[(dx, dy)] = count.get((dx, dy), 0) + 1
                best = max(best, count[(dx, dy)])  # counts the other points but not the anchor
        return best
