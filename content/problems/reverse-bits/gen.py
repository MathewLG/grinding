def generate(rng, n=8):
    """A 32-bit unsigned value with about n random bits set."""
    x = 0
    for _ in range(max(0, n)):
        x |= 1 << rng.randrange(32)
    return {"n": x}
