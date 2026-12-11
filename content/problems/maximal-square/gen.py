def generate(rng, n=4, rows=0, cols=0, ones=0.7):
    """A rows × cols matrix of "1" (probability `ones`) and "0"."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    return {"matrix": [["1" if rng.random() < ones else "0" for _ in range(cols)] for _ in range(rows)]}
