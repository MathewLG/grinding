def generate(rng, n=5, lo=0, hi=9):
    """n nodes as [val, random_index or None] pairs (sometimes an empty list when small)."""
    if n <= 7 and rng.random() < 0.08:
        return {"head": []}
    size = max(1, n)
    return {"head": [[rng.randint(lo, hi), rng.randrange(size) if rng.random() < 0.75 else None] for _ in range(size)]}
