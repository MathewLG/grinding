class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        rows, cols = len(matrix), len(matrix[0])
        l, r = 0, rows * cols - 1  # positions 0..rows*cols-1, reading the matrix row by row
        while l <= r:
            mid = (l + r) // 2
            value = matrix[mid // cols][mid % cols]  # position -> (row, column)
            if value == target:
                return True
            if value < target:
                l = mid + 1
            else:
                r = mid - 1
        return False
