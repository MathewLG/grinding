def _solved(rng):
    """A random complete, valid grid: a standard pattern with digits, rows-in-bands and columns-in-stacks shuffled."""
    digits = list("123456789")
    rng.shuffle(digits)
    rows = [b * 3 + r for b in rng.sample(range(3), 3) for r in rng.sample(range(3), 3)]
    cols = [s * 3 + c for s in rng.sample(range(3), 3) for c in rng.sample(range(3), 3)]
    return [[digits[(r * 3 + r // 3 + c) % 9] for c in cols] for r in rows]


def generate(rng, n=30, conflict=None):
    """A 9x9 board with about n filled cells taken from a valid solution. conflict: None (random), "none",
    "row", "col" or "box" plants one duplicate of that kind."""
    full = _solved(rng)
    board = [["."] * 9 for _ in range(9)]
    cells = [(r, c) for r in range(9) for c in range(9)]
    # The same digit in several boxes (never a real conflict) catches a wrong box formula.
    d = rng.choice("123456789")
    same = [(r, c) for r, c in cells if full[r][c] == d]
    for r, c in rng.sample(same, rng.randint(2, 4)):
        board[r][c] = d
    for r, c in rng.sample(cells, max(0, n - 3)):
        board[r][c] = full[r][c]
    if conflict is None:
        conflict = rng.choice(["none", "row", "col", "box"])
    if conflict != "none":
        r, c = rng.randrange(9), rng.randrange(9)
        if conflict == "row":  # same row, different box
            r2, c2 = r, rng.choice([x for x in range(9) if x // 3 != c // 3])
        elif conflict == "col":  # same column, different box
            r2, c2 = rng.choice([x for x in range(9) if x // 3 != r // 3]), c
        else:  # same box, different row and column
            r2 = rng.choice([x for x in range(r // 3 * 3, r // 3 * 3 + 3) if x != r])
            c2 = rng.choice([x for x in range(c // 3 * 3, c // 3 * 3 + 3) if x != c])
        digit = full[r][c]
        # Clear other copies of digit that would add a second, different kind of conflict.
        for rr, cc in cells:
            if board[rr][cc] == digit and (rr, cc) not in ((r, c), (r2, c2)) and any(
                    rr == a or cc == b or (rr // 3, cc // 3) == (a // 3, b // 3) for a, b in ((r, c), (r2, c2))):
                board[rr][cc] = "."
        board[r][c] = digit
        board[r2][c2] = digit
    return {"board": board}
