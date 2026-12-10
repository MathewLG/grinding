import string


def generate(rng, n=4, length=4, common=None, alphabet=3):
    """n strings that share a common prefix of random length, then diverge (or end)."""
    n = max(1, n)
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    common = rng.randint(0, length) if common is None else common
    prefix = "".join(rng.choice(letters) for _ in range(common))
    strs = []
    for _ in range(n):
        tail = "".join(rng.choice(letters) for _ in range(rng.randint(0, max(0, length - common))))
        strs.append(prefix + tail)
    return {"strs": strs}
