from itertools import permutations


class Solution:
    def solveNQueens(self, n: int) -> list[list[str]]:
        out = []
        for perm in permutations(range(n)):  # perm[r] = column of the queen in row r: rows and columns differ
            if len({r - c for r, c in enumerate(perm)}) == n and len({r + c for r, c in enumerate(perm)}) == n:
                out.append(["." * c + "Q" + "." * (n - c - 1) for c in perm])
        return out
