def generate(rng, n=6, value=None):
    """The target: `value` if given, else a random number in 1..n² (small sizes still reach 12, the first greedy trap)."""
    return {"n": value if value is not None else rng.randint(1, max(2, n * n))}
