class Solution:
    def totalNQueens(self, n: int) -> int:
        cols, diag, anti = set(), set(), set()  # columns and diagonals already attacked

        def backtrack(r):  # how many ways to finish, given safe queens in rows 0..r-1
            if r == n:
                return 1  # a queen in every row: one complete placement
            count = 0
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue  # attacked by a queen in an earlier row
                cols.add(c)
                diag.add(r - c)  # r - c is the same along a "\" diagonal
                anti.add(r + c)  # r + c is the same along a "/" diagonal
                count += backtrack(r + 1)
                cols.remove(c)  # undo: free the queen's lines for the next column
                diag.remove(r - c)
                anti.remove(r + c)
            return count

        return backtrack(0)
