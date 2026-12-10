import string


def generate(rng, n=8, m=None, alphabet=3):
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    n = max(1, n)
    if m is None:
        m = rng.randint(1, min(n, 4))
    s = "".join(rng.choice(letters) for _ in range(n))
    if m <= n and rng.random() < 0.7:
        i = rng.randrange(n - m + 1)
        chunk = list(s[i:i + m])
        rng.shuffle(chunk)
        p = "".join(chunk)
    else:
        p = "".join(rng.choice(letters) for _ in range(m))
    return {"s": s, "p": p}
