class Solution:
    def isValidSudoku(self, board: list[list[str]]) -> bool:
        rows = defaultdict(set)
        cols = defaultdict(set)
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                if d in rows[r] or d in cols[c]:
                    return False
                rows[r].add(d)
                cols[c].add(d)
        return True
