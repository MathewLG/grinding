def generate(rng, n=6, hi=5, pairs=False):
    n = max(1, n)
    if pairs:
        half = n // 2
        return {"asteroids": [1] * half + [-1] * (n - half)}
    out = []
    for _ in range(n):
        x = rng.randint(1, hi)
        out.append(x if rng.random() < 0.5 else -x)
    return {"asteroids": out}
