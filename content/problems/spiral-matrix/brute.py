class Solution:
    def spiralOrder(self, matrix: list[list[int]]) -> list[int]:
        rest = [row[:] for row in matrix]
        out = []
        while rest:
            out.extend(rest.pop(0))  # take the top row...
            if rest:  # ...then turn the rest counterclockwise, copying every cell: O(m · n) per row taken
                rest = [[rest[r][c] for r in range(len(rest))] for c in range(len(rest[0]) - 1, -1, -1)]
        return out
