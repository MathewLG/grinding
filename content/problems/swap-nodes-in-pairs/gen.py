def generate(rng, n=5):
    n = max(0, n)
    if n <= 4 and rng.random() < 0.15:
        n = 0
    return {"head": [rng.randint(1, 9) for _ in range(n)]}
