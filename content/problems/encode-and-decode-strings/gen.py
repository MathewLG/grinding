def generate(rng, n=5, maxlen=8, tricky=True):
    """n strings. tricky=True mixes in '#', ',', digits, empty strings and the odd 10+ character string."""
    letters = "abcxyz"
    special = "#,1234 " if tricky else ""
    strs = []
    count = 0 if n <= 10 and rng.random() < 0.08 else max(0, n)
    for _ in range(count):
        size = rng.randint(10, 12) if tricky and rng.random() < 0.15 else rng.randint(0, maxlen)
        strs.append("".join(rng.choice(letters + special) for _ in range(size)))
    return {"strs": strs}
