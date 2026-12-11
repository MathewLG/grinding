class Solution:
    def findMinArrowShots(self, points: list[list[int]]) -> int:
        points = sorted(points)  # by start
        arrows = 1
        x = points[0][1]  # shoot at the first balloon's right edge: it hits every balloon that starts by then
        for start, end in points[1:]:
            if start > x:  # this balloon starts after the last shot: it needs a new arrow
                arrows += 1
                x = end
        return arrows
