def generate(rng, n=4, coins=None, amount=-1):
    """1-3 distinct coins between 1 and 9 and an amount between 0 and 3n (or the given coins/amount)."""
    if coins is None:
        coins = sorted(rng.sample(range(1, 10), rng.randint(1, 3)))
    return {"coins": list(coins), "amount": amount if amount >= 0 else rng.randint(0, 3 * max(1, n))}
