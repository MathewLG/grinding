import string


def generate(rng, n=8, alphabet=3, iso=None):
    """s from a small alphabet; t is s under a random one-to-one renaming (isomorphic), or a near miss."""
    n = max(1, n)
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    s = [rng.choice(letters) for _ in range(n)]
    target = list(string.ascii_lowercase)
    rng.shuffle(target)
    rename = dict(zip(letters, target))
    t = [rename[c] for c in s]
    if iso is None:
        iso = rng.random() < 0.5
    if not iso and n >= 2:
        i = rng.randrange(n)
        if rng.random() < 0.5:
            t[i] = rng.choice(target[: len(letters) + 1])  # may merge two letters or split one
        else:
            j = rng.randrange(n)
            t[i] = t[j]
    return {"s": "".join(s), "t": "".join(t)}
