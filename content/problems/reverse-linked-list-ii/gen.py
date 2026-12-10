def generate(rng, n=5):
    n = max(1, n)
    left = rng.randint(1, n)
    right = rng.randint(left, n)
    if rng.random() < 0.25:
        left = 1
    return {"head": [rng.randint(1, 9) for _ in range(n)], "left": left, "right": right}
