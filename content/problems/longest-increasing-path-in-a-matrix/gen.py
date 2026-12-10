def generate(rng, n=4, rows=0, cols=0, top=9, snake=False):
    """A rows × cols matrix of values 0..top (sizes default to 1..n, capped at 5). snake=True: 0, 1, 2, ... laid out
    back and forth, so one increasing path covers every cell."""
    rows = rows or rng.randint(1, min(5, max(1, n)))
    cols = cols or rng.randint(1, min(5, max(1, n)))
    if snake:
        m = [[0] * cols for _ in range(rows)]
        k = 0
        for r in range(rows):
            for c in (range(cols) if r % 2 == 0 else range(cols - 1, -1, -1)):
                m[r][c] = k
                k += 1
        return {"matrix": m}
    return {"matrix": [[rng.randint(0, top) for _ in range(cols)] for _ in range(rows)]}
