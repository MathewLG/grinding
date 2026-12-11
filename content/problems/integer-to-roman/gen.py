def generate(rng, n=4, hi=3999):
    """A number in 1..hi; often one made of 4s and 9s (the subtractive cases)."""
    x = rng.randint(1, hi)
    if rng.random() < 0.4:
        x = int("".join(rng.choice("49") for _ in range(rng.randint(1, 3))))
    return {"num": x}
