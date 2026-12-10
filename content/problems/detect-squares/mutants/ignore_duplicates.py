class DetectSquares:
    def __init__(self):
        self.points = set()  # bug: a point added twice forms two different squares

    def add(self, point: list[int]) -> None:
        self.points.add((point[0], point[1]))

    def count(self, point: list[int]) -> int:
        x, y = point
        total = 0
        for px, py in self.points:
            if px == x or abs(px - x) != abs(py - y):
                continue
            if (px, y) in self.points and (x, py) in self.points:
                total += 1
        return total
