from collections import Counter


class DetectSquares:
    def __init__(self):
        self.cnt = Counter()
        self.points = []

    def add(self, point: list[int]) -> None:
        p = (point[0], point[1])
        if self.cnt[p] == 0:
            self.points.append(p)
        self.cnt[p] += 1

    def count(self, point: list[int]) -> int:
        x, y = point
        total = 0
        for px, py in self.points:
            if abs(px - x) != abs(py - y):  # bug: the query point itself passes, giving a square of side 0
                continue
            total += self.cnt[(px, py)] * self.cnt[(px, y)] * self.cnt[(x, py)]
        return total
