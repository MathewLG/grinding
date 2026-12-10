def generate(rng, n=6, limit=None, heavy=False):
    """n weights in [1, limit]. heavy=True makes most people too heavy to share, which is slow for the brute."""
    n = max(1, n)
    if limit is None:
        limit = rng.randint(3, 10)
    if heavy:
        people = [rng.randint(limit // 2 + 1, limit) for _ in range(n)]
        people[0] = 1
    else:
        people = [rng.randint(1, limit) for _ in range(n)]
    return {"people": people, "limit": limit}
