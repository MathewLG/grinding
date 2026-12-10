def generate(rng, n=5, spread=3, length=4):
    """n intervals in random order with starts from 0 to spread·n and lengths from 1 to length."""
    n = max(1, n)
    out = []
    for _ in range(n):
        s = rng.randint(0, spread * n)
        out.append([s, s + rng.randint(1, length)])
    return {"intervals": out}
