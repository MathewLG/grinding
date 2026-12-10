def generate(rng, n=8, alphabet=4):
    """A string of n characters drawn from the first `alphabet` lowercase letters (then digits and symbols)."""
    chars = ("abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&*+-=?@^_~ ")[:max(1, alphabet)]
    if n <= 12 and rng.random() < 0.05:
        return {"s": ""}
    return {"s": "".join(rng.choice(chars) for _ in range(max(0, n)))}
