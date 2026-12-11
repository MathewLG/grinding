def generate(rng, n=6, span=None, gap=None):
    """left in 0..2^n and right = left + gap (default: a random gap up to `span`, itself 2^n by default)."""
    n = max(1, n)
    left = rng.randint(0, 2 ** n)
    if gap is None:
        gap = rng.randint(0, span if span is not None else 2 ** n)
    return {"left": left, "right": left + gap}
