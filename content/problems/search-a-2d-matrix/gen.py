def generate(rng, n=6, rows=None, cols=None, present=None, last=False):
    """A rows × cols matrix whose values increase when read row by row, and a target.
    last=True targets the bottom-right value (worst case for a scan)."""
    n = max(1, n)
    if rows is None:
        rows = rng.randint(1, max(1, min(4, n)))
    if cols is None:
        cols = max(1, n // rows)
    values, x = [], rng.randint(-10, 0)
    for _ in range(rows * cols):
        x += rng.randint(1, 3)
        values.append(x)
    matrix = [values[i * cols:(i + 1) * cols] for i in range(rows)]
    if last:
        return {"matrix": matrix, "target": values[-1]}
    if present is None:
        present = rng.random() < 0.6
    if present:
        target = rng.choice(values)
    else:
        have = set(values)
        target = rng.choice([v for v in range(values[0] - 2, values[-1] + 3) if v not in have])
    return {"matrix": matrix, "target": target}
