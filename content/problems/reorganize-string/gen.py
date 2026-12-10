import string


def generate(rng, n=5, alphabet=3, skew=None):
    n = max(1, n)
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    if skew is None:
        skew = rng.random() < 0.4
    if skew:
        major = rng.choice(letters)
        k = rng.randint((n + 1) // 2 - 1, (n + 1) // 2 + 1)
        k = max(1, min(n, k))
        chars = [major] * k + [rng.choice(letters) for _ in range(n - k)]
    else:
        chars = [rng.choice(letters) for _ in range(n)]
    rng.shuffle(chars)
    return {"s": "".join(chars)}
