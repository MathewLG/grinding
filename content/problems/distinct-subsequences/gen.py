def generate(rng, n=4, trap=False):
    """s of length 1..n and t of length 1..3 over 'ab'. trap=True: s = 'a' * n and t = 'a' * (n // 2) + 'b'
    (no occurrence, but every partial match looks promising)."""
    n = max(1, n)
    if trap:
        return {"s": "a" * n, "t": "a" * (n // 2) + "b"}
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, n)))
    t = "".join(rng.choice("ab") for _ in range(rng.randint(1, 3)))
    return {"s": s, "t": t}
