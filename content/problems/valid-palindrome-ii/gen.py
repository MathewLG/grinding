import string


def generate(rng, n=7, alphabet=3, extra=None):
    """A palindrome of length n with 0, 1 or 2 extra letters inserted at random places."""
    n = max(1, n)
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    half = [rng.choice(letters) for _ in range(n // 2)]
    mid = [rng.choice(letters)] if n % 2 else []
    s = half + mid + half[::-1]
    if extra is None:
        extra = rng.choice([0, 1, 1, 2])
    for _ in range(extra):
        s.insert(rng.randint(0, len(s)), rng.choice(letters))
    return {"s": "".join(s)}
