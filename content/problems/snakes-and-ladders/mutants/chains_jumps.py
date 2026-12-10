from collections import deque


class Solution:
    def snakesAndLadders(self, board: list[list[int]]) -> int:
        n = len(board)

        def cell(s):  # square number s (from 1) -> (row, col) on the board
            r, c = divmod(s - 1, n)  # r-th line from the bottom, c-th square along it
            col = c if r % 2 == 0 else n - 1 - c  # every other line runs right to left
            return n - 1 - r, col

        target = n * n
        moves = {1: 0}  # square -> fewest rolls to reach it
        queue = deque([1])
        while queue:
            s = queue.popleft()
            for nxt in range(s + 1, min(s + 6, target) + 1):  # the six faces of the die
                for _ in range(target):  # keeps following jumps from where it lands
                    r, c = cell(nxt)
                    if board[r][c] == -1:
                        break
                    nxt = board[r][c]
                if nxt == target:
                    return moves[s] + 1
                if nxt not in moves:  # first visit = fewest rolls (BFS)
                    moves[nxt] = moves[s] + 1
                    queue.append(nxt)
        return -1  # the last square can't be reached
