class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        firsts = [row[0] for row in matrix]
        i = bisect.bisect_right(firsts, target) - 1
        return i >= 0 and matrix[i][0] == target
