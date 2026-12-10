def generate(rng, n=4, ones=False):
    """A digit string of length n ≥ 1, biased toward 1, 2 and 0 so two-digit codes and zeros are common.
    ones=True: all '1's (the most decodings for its length)."""
    n = max(1, n)
    if ones:
        return {"s": "1" * n}
    return {"s": "".join(rng.choice("1112220345678926") for _ in range(n))}
