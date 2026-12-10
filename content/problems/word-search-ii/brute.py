class Solution:
    def findWords(self, board: list[list[str]], words: list[str]) -> list[str]:
        rows, cols = len(board), len(board[0])

        def exist(w):  # Word Search, once per word
            def dfs(r, c, i):
                if i == len(w):
                    return True
                if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != w[i]:
                    return False
                board[r][c] = "#"
                ok = any(dfs(r + dr, c + dc, i + 1) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                board[r][c] = w[i]
                return ok
            return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))

        return [w for w in set(words) if exist(w)]
