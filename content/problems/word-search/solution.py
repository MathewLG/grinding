class Solution:
    def exist(self, board: list[list[str]], word: str) -> bool:
        rows, cols = len(board), len(board[0])

        def dfs(r, c, i):  # can word[i:] be spelled starting at cell (r, c)?
            if i == len(word):
                return True  # every letter is matched
            if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[i]:
                return False  # off the board, or the wrong letter (cells on the path hold '#')
            board[r][c] = "#"  # this cell is on the current path
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                     dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
            board[r][c] = word[i]  # free the cell for other paths
            return found

        return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
