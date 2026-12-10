def generate(rng, n=8, value=None):
    """`value` if given; else a number up to 25·n, often a multiple of 25 or a power of 5 (so small sizes reach 25)."""
    if value is not None:
        return {"n": value}
    top = max(25, 25 * n)
    roll = rng.random()
    if roll < 0.3:
        return {"n": rng.choice([p for p in (5, 25, 125, 625) if p <= top] or [5])}
    if roll < 0.6:
        return {"n": 25 * rng.randint(0, top // 25) + rng.randint(0, 4)}
    return {"n": rng.randint(0, top)}
