def visualize(v, board):
    rows, cols = len(board), len(board[0])
    v.grid("board", board)
    stack = [(r, c) for r in range(rows) for c in (0, cols - 1)]
    stack += [(r, c) for r in (0, rows - 1) for c in range(cols)]
    v.step(at="stack += [(r, c) for r in (0, rows - 1)", say="An 'O' region survives only if it touches the border. So instead of "
           "checking each region, start from the border cells and mark every 'O' you can reach as safe ('S').",
           marks={"board": {(r, c): "active" for r, c in set(stack)}})
    budget = [90]
    while stack:
        r, c = stack.pop()
        if 0 <= r < rows and 0 <= c < cols and board[r][c] == "O":
            board[r][c] = "S"
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at='board[r][c] = "S"', say=f"({r}, {c}) is an 'O' connected to the border: mark it safe.",
                       marks={"board": {(r, c): "hit"}})
    caught = [(r, c) for r in range(rows) for c in range(cols) if board[r][c] == "O"]
    v.step(at='board[r][c] = "O" if board[r][c] == "S" else "X"', say=(f"Every 'O' still unmarked ({len(caught)} cell(s)) is "
           "surrounded: flip it to 'X'. Then turn the safe 'S' cells back into 'O'.") if caught else
           "No 'O' is surrounded. Turn the safe 'S' cells back into 'O'.", marks={"board": {p: "miss" for p in caught}})
    for r in range(rows):
        for c in range(cols):
            board[r][c] = "O" if board[r][c] == "S" else "X"
    v.step(at="for r in range(rows):", say="Done: only regions that touch the border are left as 'O'.")
    return board
