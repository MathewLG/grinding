def generate(rng, n=7, kinds=4, two=False):
    n = max(1, n)
    if two:
        return {"fruits": [rng.randint(0, 1) for _ in range(n)]}
    return {"fruits": [rng.randint(0, max(0, kinds - 1)) for _ in range(n)]}
