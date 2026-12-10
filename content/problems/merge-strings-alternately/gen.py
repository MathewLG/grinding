import string


def generate(rng, n=4, m=None, alphabet=6):
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    if m is None:
        m = max(1, n + rng.randint(-3, 3))
    n = max(1, n)
    return {"word1": "".join(rng.choice(letters) for _ in range(n)),
            "word2": "".join(rng.choice(letters) for _ in range(max(1, m)))}
