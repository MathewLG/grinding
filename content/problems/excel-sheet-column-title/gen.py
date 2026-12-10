def generate(rng, n=3):
    """A column number with up to n letters; often a multiple of 26 (the tricky 'Z' cases)."""
    n = max(1, n)
    top = sum(26 ** k for k in range(1, n + 1))
    x = rng.randint(1, top)
    if rng.random() < 0.3:
        x = max(26, x - x % 26)
    return {"columnNumber": x}
