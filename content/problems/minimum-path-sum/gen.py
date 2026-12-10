def generate(rng, n=4, rows=0, cols=0, hi=9):
    """A rows × cols grid of numbers in 0..hi."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    return {"grid": [[rng.randint(0, hi) for _ in range(cols)] for _ in range(rows)]}
