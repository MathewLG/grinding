def generate(rng, n=7, k=None, ones=0.6):
    n = max(1, n)
    if k is None:
        k = rng.randint(0, 3)
    return {"nums": [1 if rng.random() < ones else 0 for _ in range(n)], "k": k}
