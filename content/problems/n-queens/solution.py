class Solution:
    def solveNQueens(self, n: int) -> list[list[str]]:
        cols, diag, anti = set(), set(), set()  # columns and diagonals already attacked
        board = [["."] * n for _ in range(n)]
        out = []

        def backtrack(r):  # place one queen in row r (rows above already have theirs)
            if r == n:
                out.append(["".join(row) for row in board])  # a queen in every row: a solution
                return
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue  # attacked by a queen in an earlier row
                cols.add(c)
                diag.add(r - c)  # r - c is the same along a "\" diagonal
                anti.add(r + c)  # r + c is the same along a "/" diagonal
                board[r][c] = "Q"
                backtrack(r + 1)
                board[r][c] = "."  # undo: remove the queen and free its lines
                cols.remove(c)
                diag.remove(r - c)
                anti.remove(r + c)

        backtrack(0)
        return out
