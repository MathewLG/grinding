class Solution:
    def numSquares(self, n: int) -> int:
        fewest = [1] + [n] * n  # fewest[i]: fewest squares adding up to i (n ones always work)
        for i in range(1, n + 1):
            j = 1
            while j * j <= i:
                fewest[i] = min(fewest[i], fewest[i - j * j] + 1)  # last square j², on top of the best for i - j²
                j += 1
        return fewest[n]
