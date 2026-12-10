class DetectSquares:
    def __init__(self):
        self.pts = []  # every added point, duplicates included

    def add(self, point: list[int]) -> None:
        self.pts.append((point[0], point[1]))

    def count(self, point: list[int]) -> int:
        x, y = point
        total = 0
        for px, py in self.pts:  # every added point as the far corner
            if px != x and abs(px - x) == abs(py - y):
                a = sum(1 for p in self.pts if p == (px, y))  # rescan for the other two corners: O(n) each
                b = sum(1 for p in self.pts if p == (x, py))
                total += a * b
        return total
