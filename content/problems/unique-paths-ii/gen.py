def generate(rng, n=4, rows=0, cols=0, density=0.2):
    """A rows × cols grid with obstacles (1) placed with probability `density`."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    return {"obstacleGrid": [[1 if rng.random() < density else 0 for _ in range(cols)] for _ in range(rows)]}
