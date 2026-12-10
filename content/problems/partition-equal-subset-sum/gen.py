def generate(rng, n=4, top=9, evens=False):
    """n ≥ 1 numbers between 1 and top. evens=True: n copies of 2 (n odd makes half the total odd and unreachable,
    so the search can't stop early)."""
    n = max(1, n)
    if evens:
        return {"nums": [2] * n}
    return {"nums": [rng.randint(1, top) for _ in range(n)]}
