from itertools import permutations


class Solution:
    def totalNQueens(self, n: int) -> int:
        count = 0
        for perm in permutations(range(n)):  # perm[r] = column of the queen in row r: rows and columns differ
            if len({r - c for r, c in enumerate(perm)}) == n and len({r + c for r, c in enumerate(perm)}) == n:
                count += 1
        return count
