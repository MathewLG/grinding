class Solution:
    def findMinArrowShots(self, points: list[list[int]]) -> int:
        left = [p[:] for p in points]
        arrows = 0
        while left:  # shoot at the smallest right edge left, remove what it hits, repeat
            x = min(end for _, end in left)
            left = [p for p in left if not (p[0] <= x <= p[1])]
            arrows += 1
        return arrows
