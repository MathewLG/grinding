def generate(rng, n=6, hi=5, falling=False):
    """n ratings in 0..hi; falling=True gives a strictly decreasing line (worst case for repeated sweeps)."""
    n = max(1, n)
    if falling:
        return {"ratings": list(range(n, 0, -1))}
    return {"ratings": [rng.randint(0, hi) for _ in range(n)]}
