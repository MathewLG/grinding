def generate(rng, n=8, alphabet=3, k=None):
    """n uppercase letters from the first `alphabet` letters, and 0 ≤ k ≤ n."""
    n = max(1, n)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:max(1, alphabet)]
    if k is None:
        k = rng.randint(0, min(n, 3))
    return {"s": "".join(rng.choice(letters) for _ in range(n)), "k": k}
