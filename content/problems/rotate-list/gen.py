def generate(rng, n=5, k=None):
    n = max(0, n)
    if n <= 4 and rng.random() < 0.15:
        n = 0
    if k is None:
        k = rng.randint(0, 3 * max(1, n))
    return {"head": [rng.randint(0, 9) for _ in range(n)], "k": k}
