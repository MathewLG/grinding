def generate(rng, n=8, m=None, alphabet=3, late=False):
    """s of length n and t of length m over a small alphabet (t may be impossible to cover).
    late=True makes t need a letter that only appears at the very end of s."""
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"[:max(1, alphabet)]
    n = max(1, n)
    if m is None:
        m = rng.randint(1, max(1, min(n, 3)))
    if late:
        s = "".join(rng.choice(letters) for _ in range(n - 1)) + "z"
        t = "".join(rng.choice(letters) for _ in range(max(0, m - 1))) + "z"
        return {"s": s, "t": t}
    s = "".join(rng.choice(letters) for _ in range(n))
    t = "".join(rng.choice(letters) for _ in range(m))
    return {"s": s, "t": t}
