class Solution:
    def spiralOrder(self, matrix: list[list[int]]) -> list[int]:
        out = []
        top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1  # the unvisited block
        while top <= bottom and left <= right:
            for c in range(left, right + 1):  # top row, left to right
                out.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):  # right column, top to bottom
                out.append(matrix[r][right])
            right -= 1
            if top <= bottom:  # a bottom row is still unvisited
                for c in range(right, left - 1, -1):  # bottom row, right to left
                    out.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:  # a left column is still unvisited
                for r in range(bottom, top - 1, -1):  # left column, bottom to top
                    out.append(matrix[r][left])
                left += 1
        return out
