def generate(rng, n=4, top=0):
    """n ≥ 1 integers between -top and top (default top = n, so duplicates happen)."""
    n = max(1, n)
    top = top or n
    return {"nums": [rng.randint(-top, top) for _ in range(n)]}
