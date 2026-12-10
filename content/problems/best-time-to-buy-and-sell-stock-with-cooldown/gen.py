def generate(rng, n=4, top=9, zigzag=False):
    """n ≥ 1 prices between 0 and top. zigzag=True: 1, 5, 1, 5, ... (many profitable trades, worst case for search)."""
    n = max(1, n)
    if zigzag:
        return {"prices": [1 if i % 2 == 0 else 5 for i in range(n)]}
    return {"prices": [rng.randint(0, top) for _ in range(n)]}
