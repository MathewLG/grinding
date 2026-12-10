def _path_word(rng, board, length):
    rows, cols = len(board), len(board[0])
    r, c = rng.randrange(rows), rng.randrange(cols)
    seen = {(r, c)}
    out = [board[r][c]]
    while len(out) < length:
        nxt = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if 0 <= r + dr < rows and 0 <= c + dc < cols and (r + dr, c + dc) not in seen]
        if not nxt:
            break
        r, c = rng.choice(nxt)
        seen.add((r, c))
        out.append(board[r][c])
    return "".join(out)


def generate(rng, n=4, rows=0, cols=0, alpha="ABC", present=-1.0, worst=False):
    """A board (about n cells unless rows/cols are given) and a word of length up to n that is spelled along a real
    path with probability `present` (default 0.5), otherwise random letters. worst=True: the classic exhaustive case."""
    n = max(1, n)
    if worst:  # a board of A's and a word of A's ending in B: every path is explored and none matches
        rows, cols = rows or 4, cols or 4
        return {"board": [["A"] * cols for _ in range(rows)], "word": "A" * (n - 1) + "B"}
    rows = rows or rng.randint(1, max(1, min(4, n)))
    cols = cols or max(1, (n + rows - 1) // rows)
    board = [[rng.choice(alpha) for _ in range(cols)] for _ in range(rows)]
    k = rng.randint(1, max(1, min(n, rows * cols)))
    p = 0.5 if present < 0 else present
    word = _path_word(rng, board, k) if rng.random() < p else "".join(rng.choice(alpha) for _ in range(k))
    return {"board": board, "word": word}
