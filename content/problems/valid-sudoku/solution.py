class Solution:
    def isValidSudoku(self, board: list[list[str]]) -> bool:
        rows = defaultdict(set)  # row index -> digits seen in that row
        cols = defaultdict(set)  # column index -> digits seen in that column
        boxes = defaultdict(set)  # (r // 3, c // 3) -> digits seen in that 3x3 box
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue  # empty cells never conflict
                box = (r // 3, c // 3)
                if d in rows[r] or d in cols[c] or d in boxes[box]:
                    return False  # d already appeared in this row, column or box
                rows[r].add(d)
                cols[c].add(d)
                boxes[box].add(d)
        return True
