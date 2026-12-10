def generate(rng, n=5, hi=6):
    n = max(0, n)
    if n <= 4 and rng.random() < 0.15:
        n = 0
    return {"head": [rng.randint(0, hi) for _ in range(n)], "x": rng.randint(0, hi + 1)}
