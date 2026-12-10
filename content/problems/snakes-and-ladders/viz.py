from collections import deque


def visualize(v, board):
    n = len(board)

    def cell(s):
        r, c = divmod(s - 1, n)
        col = c if r % 2 == 0 else n - 1 - c
        return n - 1 - r, col

    v.grid("board", board)
    target = n * n
    moves = {1: 0}
    queue = deque([1])
    q = []
    v.array("queue (squares)", q)
    budget = [120]

    def seen_marks(extra=None):
        m = {cell(s): "done" for s in moves}
        m.update(extra or {})
        return {"board": m}

    def step(at, say, extra=None, **kw):
        if budget[0] > 0:
            budget[0] -= 1
            q[:] = list(queue)
            v.step(at=at, say=say, marks=seen_marks(extra), **kw)

    v.step(at="queue = deque([1])", say=f"Square 1 is the bottom-left cell; numbers snake upward, each line reversing direction. "
           f"Every roll costs the same, so a breadth-first search from square 1 finds the fewest rolls to square {target}.",
           marks=seen_marks({cell(1): "active"}))
    while queue:
        s = queue.popleft()
        step("s = queue.popleft()", f"Square {s}, reached in {moves[s]} roll(s). Try the six faces: squares {s + 1}..{min(s + 6, target)}.",
             {cell(s): "active"}, vars={"s": s, "rolls": moves[s]})
        for nxt in range(s + 1, min(s + 6, target) + 1):
            r, c = cell(nxt)
            land = nxt
            if board[r][c] != -1:
                nxt = board[r][c]
                kind = "ladder" if nxt > land else "snake"
                step("nxt = board[r][c]  # take the snake or ladder", f"Square {land} holds a {kind}: the roll ends on square {nxt}, "
                     "and we don't follow any further jump from there.", {(r, c): "hit", cell(nxt): "push"})
            if nxt == target:
                step("return moves[s] + 1", f"Square {target} is reached with roll {moves[s] + 1}. BFS explores by number of rolls, "
                     "so nothing shorter exists.", {cell(target): "match"})
                return moves[s] + 1
            if nxt not in moves:
                moves[nxt] = moves[s] + 1
                queue.append(nxt)
                step("queue.append(nxt)", f"Square {nxt} is new: it takes {moves[nxt]} roll(s). Queue it.", {cell(nxt): "push"})
    step("return -1  # the last square can't be reached", "The queue is empty and the last square was never reached: -1.")
    return -1
