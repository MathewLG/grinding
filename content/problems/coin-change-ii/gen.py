def generate(rng, n=4, coins=None, amount=-1):
    """1-3 distinct coins from 1 to 9 and an amount from 0 to 3n (or the given coins/amount)."""
    if coins is None:
        coins = sorted(rng.sample(range(1, 10), rng.randint(1, 3)))
    return {"amount": amount if amount >= 0 else rng.randint(0, 3 * max(1, n)), "coins": list(coins)}
