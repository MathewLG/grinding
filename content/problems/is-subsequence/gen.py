import string


def generate(rng, n=4, m=None, alphabet=3, sub=None):
    """t of length m; s of length n is picked from t in order (a subsequence) or nearly so."""
    n = max(0, n)
    m = max(n, m if m is not None else n + rng.randint(0, 4))
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    t = [rng.choice(letters) for _ in range(m)]
    idx = sorted(rng.sample(range(m), n))
    s = [t[i] for i in idx]
    if sub is None:
        sub = rng.random() < 0.5
    if not sub and n >= 1:
        r = rng.random()
        if r < 0.4 and n >= 2:
            k = rng.randrange(n - 1)
            s[k], s[k + 1] = s[k + 1], s[k]
        elif r < 0.7:
            s[rng.randrange(n)] = "z"
        else:
            s.append(rng.choice(letters))
    return {"s": "".join(s), "t": "".join(t)}
