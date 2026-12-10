def generate(rng, n=3):
    """An n × n matrix holding 1 .. n² in random order."""
    n = max(1, n)
    vals = list(range(1, n * n + 1))
    rng.shuffle(vals)
    return {"matrix": [vals[r * n:(r + 1) * n] for r in range(n)]}
