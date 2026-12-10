from collections import Counter


class DetectSquares:
    def __init__(self):
        self.cnt = Counter()  # (x, y) -> how many times that point was added
        self.points = []  # each distinct point once

    def add(self, point: list[int]) -> None:
        p = (point[0], point[1])
        if self.cnt[p] == 0:
            self.points.append(p)
        self.cnt[p] += 1

    def count(self, point: list[int]) -> int:
        x, y = point
        total = 0
        for px, py in self.points:  # try each stored point as the corner diagonally opposite the query
            if px == x or abs(px - x) != abs(py - y):
                continue  # not the far corner of a square with positive area
            total += self.cnt[(px, py)] * self.cnt[(px, y)] * self.cnt[(x, py)]  # the other two corners are fixed
        return total
