class Solution:
    def gameOfLife(self, board: list[list[int]]) -> None:
        rows, cols = len(board), len(board[0])
        for r in range(rows):
            for c in range(cols):
                live = 0
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if (dr or dc) and 0 <= nr < rows and 0 <= nc < cols:
                            live += board[nr][nc] & 1  # bit 0 is still the current state
                if live == 3 or (live == 2 and board[r][c] & 1):
                    board[r][c] |= 2  # bit 1 holds the next state
        for r in range(rows):
            for c in range(cols):
                board[r][c] >>= 1  # keep only the next state
