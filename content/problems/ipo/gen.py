def generate(rng, n=5, k=None, w=None, hi=10):
    n = max(1, n)
    profits = [rng.randint(0, hi) for _ in range(n)]
    capital = [rng.randint(0, hi) for _ in range(n)]
    if k is None:
        k = rng.randint(1, n + 1)
    if w is None:
        w = rng.randint(0, hi // 2)
    return {"k": k, "w": w, "profits": profits, "capital": capital}
