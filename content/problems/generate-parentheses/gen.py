def generate(rng, n=3, cap=None):
    """The number of pairs. `cap` keeps small inputs small enough to visualize."""
    n = max(1, n)
    return {"n": min(n, cap) if cap else n}
