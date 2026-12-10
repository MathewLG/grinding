from collections import deque


class Solution:
    def wallsAndGates(self, rooms: list[list[int]]) -> None:
        rows, cols = len(rooms), len(rooms[0])
        gates = [(r, c) for r in range(rows) for c in range(cols) if rooms[r][c] == 0]
        for g in gates:  # a separate BFS from every gate, keeping the minimum
            dist = {g: 0}
            queue = deque([g])
            while queue:
                r, c = queue.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and rooms[nr][nc] > 0 and (nr, nc) not in dist:
                        dist[(nr, nc)] = dist[(r, c)] + 1
                        rooms[nr][nc] = min(rooms[nr][nc], dist[(nr, nc)])
                        queue.append((nr, nc))
