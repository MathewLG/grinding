def visualize(v, n):
    board = [["."] * n for _ in range(n)]
    v.grid("board", board)
    out = []
    v.array("solutions found", out)
    cols, diag, anti = set(), set(), set()
    sols = []
    budget = [120]

    def attacked():
        return {(r, c): "skip" for r in range(n) for c in range(n)
                if board[r][c] == "." and (c in cols or r - c in diag or r + c in anti)}

    def step(at, say, extra=None):
        if budget[0] <= 0:
            return
        budget[0] -= 1
        m = attacked()
        m.update({(r, c): "done" for r in range(n) for c in range(n) if board[r][c] == "Q"})
        m.update(extra or {})
        v.step(at=at, say=say, marks={"board": m})

    v.step(at="backtrack(0)", say=f"Each row needs exactly one queen, so place them row by row. A queen attacks its column and both "
           "diagonals; cells already attacked are greyed out.")

    def bt(r):
        if r == n:
            sols.append(["".join(row) for row in board])
            out.append(len(out) + 1)
            step('out.append(["".join(row) for row in board])', f"A queen in all {n} rows and none attack each other: solution #{len(out)}.")
            return
        for c in range(n):
            if c in cols or r - c in diag or r + c in anti:
                why = "column" if c in cols else ("\\ diagonal" if r - c in diag else "/ diagonal")
                step("continue  # attacked", f"Row {r}, column {c} is attacked along its {why}.", {(r, c): "miss"})
                continue
            cols.add(c); diag.add(r - c); anti.add(r + c)
            board[r][c] = "Q"
            step('board[r][c] = "Q"', f"Row {r}, column {c} is safe: place a queen and move on to row {r + 1}."
                 if r + 1 < n else f"Row {r}, column {c} is safe: place the last queen.", {(r, c): "push"})
            bt(r + 1)
            board[r][c] = "."
            cols.remove(c); diag.remove(r - c); anti.remove(r + c)
            step('board[r][c] = "."  # undo', f"Back in row {r}: remove the queen from column {c} and try the next column.")

    bt(0)
    v.step(at="return out", say=f"{len(sols)} solution(s) for n = {n}.")
    return sols
