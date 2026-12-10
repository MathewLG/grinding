def _path_word(rng, board, length):
    """Spell a word along a random non-repeating path on the board (it may stop early if boxed in)."""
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


def generate(rng, n=6, size=0, alpha="", lo=0, hi=0, heavy=False):
    """A board and n distinct words: about half are spelled along real paths, the rest are random (mostly absent).
    Defaults scale with n: small boards and short words for small n. heavy=True: groups of words that share all
    but their last letter, which punishes searching for each word separately."""
    size = size or (3 if n <= 8 else 12)
    alpha = alpha or ("abc" if n <= 8 else "abcde")
    lo = lo or (2 if n <= 8 else 5)
    hi = hi or (4 if n <= 8 else 9)
    board = [[rng.choice(alpha) for _ in range(size)] for _ in range(size)]
    words = set()
    if heavy:  # many words share long prefixes that really are on the board, and differ only at the end
        while len(words) < n:
            base = _path_word(rng, board, hi)
            for ch in alpha:  # every possible last letter: at most one of them is really on the board
                words.add(base[:-1] + ch)
        return {"board": board, "words": sorted(words)[:n]}
    tries = 0
    while len(words) < n and tries < 50 * n:
        tries += 1
        k = rng.randint(lo, hi)
        if rng.random() < 0.5:
            w = _path_word(rng, board, k)
        else:
            w = "".join(rng.choice(alpha) for _ in range(k))
        words.add(w)
    return {"board": board, "words": sorted(words)}
