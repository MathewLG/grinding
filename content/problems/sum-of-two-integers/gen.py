def generate(rng, n=8, exact=False):
    """a and b from -10n to 10n; with exact, a = 7 and b = n."""
    n = max(1, n)
    if exact:
        return {"a": 7, "b": n}
    return {"a": rng.randint(-10 * n, 10 * n), "b": rng.randint(-10 * n, 10 * n)}
