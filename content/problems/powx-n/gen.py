def generate(rng, n=4, x=0.0, exact=False):
    """x from -2 to 2 (non-zero, two decimals) and an exponent from -n to n (exactly n with exact)."""
    if not x:
        x = 0.0
        while x == 0:
            x = round(rng.uniform(-2, 2), 2)
    return {"x": x, "n": n if exact else rng.randint(-max(1, n), max(1, n))}
