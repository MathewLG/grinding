def generate(rng, n=5, k=None):
    """1 ≤ k ≤ n; k is random when not given."""
    n = max(1, n)
    if k is None:
        k = rng.randint(1, n)
    return {"n": n, "k": max(1, min(k, n))}
