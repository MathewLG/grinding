def generate(rng, n=6, lo=1, hi=9):
    """A complete tree with n nodes: in level order, a complete tree has no gaps."""
    n = max(0, n)
    if n <= 3 and rng.random() < 0.1:
        n = 0
    return {"root": [rng.randint(lo, hi) for _ in range(n)]}
