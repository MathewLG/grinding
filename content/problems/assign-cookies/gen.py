def generate(rng, n=5, hi=10, glo=1, exact=False):
    """Up to n children (greed in glo..hi) and up to n cookies (size in 1..hi); exactly n of each when exact."""
    n = max(1, n)
    kids = n if exact else rng.randint(1, n)
    cookies = n if exact else rng.randint(0, n)
    return {"g": [rng.randint(glo, hi) for _ in range(kids)], "s": [rng.randint(1, hi) for _ in range(cookies)]}
