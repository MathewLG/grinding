def visualize(v, board):
    B = "board"
    v.grid(B, board)
    rows, cols = len(board), len(board[0])
    v.step(at="rows, cols = len(board), len(board[0])", say="Every cell must be updated from the OLD board. To do it in "
           "place, keep the current state in bit 0 and write the next state into bit 1: 0 = dead→dead, 1 = alive→dead, "
           "2 = dead→alive, 3 = alive→alive. Neighbours read only bit 0, so updates don't disturb them.")
    budget = 60
    for r in range(rows):
        for c in range(cols):
            live = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nr, nc = r + dr, c + dc
                    if (dr or dc) and 0 <= nr < rows and 0 <= nc < cols:
                        live += board[nr][nc] & 1
            alive = board[r][c] & 1
            nxt = live == 3 or (live == 2 and alive)
            if nxt:
                board[r][c] |= 2
            if budget > 0 and bool(alive) != bool(nxt):
                budget -= 1
                if nxt:
                    why = f"dead with exactly 3 live neighbours: it's born. Store 2 (bit 1 set, bit 0 still 0)."
                else:
                    why = (f"alive with {live} live neighbour{'s' if live != 1 else ''}: it dies of "
                           f"{'loneliness' if live < 2 else 'overcrowding'}. It stays 1 for now, so neighbours still see it alive.")
                v.step(at="board[r][c] |= 2  # bit 1 holds the next state" if nxt else "live += board[nr][nc] & 1",
                       say=f"({r}, {c}) is {why}", marks={B: {(r, c): "insert" if nxt else "miss"}},
                       vars={"r": r, "c": c, "live neighbours": live})
    v.step(at="board[r][c] >>= 1  # keep only the next state", say="All decisions are made. Shift every cell right by "
           "one bit: bit 1 (the next state) becomes the cell's value.")
    for r in range(rows):
        for c in range(cols):
            board[r][c] >>= 1
    v.step(at="board[r][c] >>= 1  # keep only the next state", say="This is the next generation.")
    return board
