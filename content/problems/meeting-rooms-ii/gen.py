def generate(rng, n=5, spread=3, length=5):
    """n meetings in random order, starting from 0 to spread·n and lasting 1 to length."""
    n = max(1, n)
    out = []
    for _ in range(n):
        s = rng.randint(0, spread * n)
        out.append([s, s + rng.randint(1, length)])
    return {"intervals": out}
