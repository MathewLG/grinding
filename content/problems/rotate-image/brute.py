class Solution:
    def rotate(self, matrix: list[list[int]]) -> None:
        n = len(matrix)
        for layer in range(n // 2):
            lo, hi = layer, n - 1 - layer
            ring = ([(lo, c) for c in range(lo, hi)] + [(r, hi) for r in range(lo, hi)]
                    + [(hi, c) for c in range(hi, lo, -1)] + [(r, lo) for r in range(hi, lo, -1)])
            for _ in range(hi - lo):  # shift the ring one step clockwise, side - 1 times: O(n³) overall
                prev = matrix[ring[-1][0]][ring[-1][1]]
                for r, c in ring:
                    matrix[r][c], prev = prev, matrix[r][c]
