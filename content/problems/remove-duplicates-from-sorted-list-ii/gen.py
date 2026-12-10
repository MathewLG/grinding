def generate(rng, n=6, distinct=False):
    """A sorted list with runs of repeats (distinct=True: no repeats)."""
    n = max(0, n)
    if distinct:
        return {"head": list(range(n))}
    if n <= 4 and rng.random() < 0.15:
        return {"head": []}
    vals, x = [], rng.randint(-3, 3)
    for _ in range(n):
        vals.append(x)
        if rng.random() < 0.5:
            x += rng.randint(1, 2)
    return {"head": vals}
