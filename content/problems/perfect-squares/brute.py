class Solution:
    def numSquares(self, n: int) -> int:
        squares = {k * k for k in range(1, n + 1) if k * k <= n}
        fewest = [0] + [n] * n
        for i in range(1, n + 1):
            for prev in range(i):  # try every smaller total, not only those a square away
                if i - prev in squares:
                    fewest[i] = min(fewest[i], fewest[prev] + 1)
        return fewest[n]
