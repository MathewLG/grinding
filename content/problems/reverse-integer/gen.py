def generate(rng, n=4, big=False):
    """A signed number with 1 to n + 1 digits, sometimes with trailing zeros; with big, sometimes a 10-digit number
    whose reversal overflows 32 bits."""
    if big and rng.random() < 0.5:
        x = rng.randint(1_000_000_003, 2_147_483_647)
        return {"x": x if rng.random() < 0.5 else -x}
    x = rng.randint(0, 10 ** (max(1, n) + 1) - 1)
    if rng.random() < 0.3:
        x *= 10 ** rng.randint(1, 2)
    return {"x": x if rng.random() < 0.6 else -x}
