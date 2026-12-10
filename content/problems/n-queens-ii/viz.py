def visualize(v, n):
    board = [["."] * n for _ in range(n)]
    v.grid("board", board)
    cols, diag, anti = set(), set(), set()
    total = [0]
    budget = [150]  # big boards: keep the first frames, the search still runs to the end

    def attacked():
        return {(r, c): "skip" for r in range(n) for c in range(n)
                if board[r][c] == "." and (c in cols or r - c in diag or r + c in anti)}

    def step(at, say, extra=None, vars=None):
        if budget[0] <= 0:
            return
        budget[0] -= 1
        m = attacked()
        m.update({(r, c): "done" for r in range(n) for c in range(n) if board[r][c] == "Q"})
        m.update(extra or {})
        v.step(at=at, say=say, marks={"board": m}, vars={"solutions": total[0], **(vars or {})})

    v.step(at="return backtrack(0)", say=f"One queen per row, so search row by row. Each call returns how many ways the rows "
           "below it can be finished; nothing has to be stored, only counted. Attacked cells are greyed out.",
           vars={"solutions": 0})

    def bt(r):
        if r == n:
            total[0] += 1
            step("return 1  # a queen in every row", f"All {n} rows hold a safe queen: this placement counts 1. Found so far: {total[0]}.")
            return 1
        count = 0
        for c in range(n):
            if c in cols or r - c in diag or r + c in anti:
                why = "column" if c in cols else ("\\ diagonal" if r - c in diag else "/ diagonal")
                step("continue  # attacked", f"Row {r}, column {c} is attacked along its {why}.", {(r, c): "miss"})
                continue
            cols.add(c); diag.add(r - c); anti.add(r + c)
            board[r][c] = "Q"
            step("count += backtrack(r + 1)", f"Row {r}, column {c} is safe: place a queen and count the ways to finish "
                 f"rows {r + 1}..{n - 1}." if r + 1 < n else f"Row {r}, column {c} is safe: place the last queen.", {(r, c): "push"})
            got = bt(r + 1)
            count += got
            board[r][c] = "."
            cols.remove(c); diag.remove(r - c); anti.remove(r + c)
            step("cols.remove(c)  # undo", f"Column {c} in row {r} led to {got} placement(s). Remove the queen, free its lines, "
                 "and try the next column.", vars={"count (this row)": count})
        return count

    ans = bt(0)
    v.step(at="return count", say=f"Row 0's count adds up every branch: {ans} placement(s) for n = {n}.", vars={"solutions": ans})
    return ans
