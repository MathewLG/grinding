def visualize(v, board, word):
    board = [list(row) for row in board]
    show = [row[:] for row in board]
    v.grid("board", show)
    v.array("word", list(word))
    rows, cols = len(board), len(board[0])
    path = []
    budget = [110]

    def step(at, say, cell=None, mark=None, i=None):
        if budget[0] <= 0:
            return
        budget[0] -= 1
        gm = {p: "active" for p in path}
        if cell is not None and mark:
            gm[cell] = mark
        wm = {j: "match" for j in range(len(path))}
        v.step(at=at, say=say, marks={"board": gm, "word": wm},
               pointers={"word": {"i": i}} if i is not None and i < len(word) else None)

    v.step(at="return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))",
           say=f"Try every cell as the start of '{word}'. From a cell, spell the rest by stepping up, down, left or right, "
               "never reusing a cell on the current path.")

    def dfs(r, c, i):
        if i == len(word):
            step("return True  # every letter", f"All {len(word)} letters matched along the highlighted path: '{word}' is on the board.", i=i)
            return True
        if not (0 <= r < rows and 0 <= c < cols):
            return False
        if board[r][c] != word[i]:
            if path:
                step("return False  # off the board", (f"({r}, {c}) is already on the path and can't be reused: dead end."
                                                       if board[r][c] == "#" else
                                                       f"({r}, {c}) holds '{board[r][c]}' but word[{i}] is '{word[i]}': dead end."),
                     (r, c), "miss", i)
            return False
        board[r][c] = "#"
        path.append((r, c))
        step('board[r][c] = "#"', f"({r}, {c}) is '{word[i]}' = word[{i}]. Mark it used and look for '{word[i + 1]}' next to it."
             if i + 1 < len(word) else f"({r}, {c}) is '{word[i]}', the last letter.", (r, c), "hit", i)
        found = dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1)
        board[r][c] = word[i]
        if not found:
            path.pop()
            step("board[r][c] = word[i]", f"No way to continue from ({r}, {c}): free it and back up.", (r, c), "skip",
                 len(path))
        return found

    ans = any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
    if not ans:
        v.step(at="return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))",
               say=f"No starting cell works: '{word}' isn't on the board.")
    return ans
