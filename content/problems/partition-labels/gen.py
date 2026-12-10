import string


def generate(rng, n=8, k=0):
    """n letters drawn from the first k letters of the alphabet (1-6 when 0)."""
    k = k or rng.randint(1, 6)
    return {"s": "".join(rng.choice(string.ascii_lowercase[:k]) for _ in range(max(1, n)))}
