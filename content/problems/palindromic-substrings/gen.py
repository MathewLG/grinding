def generate(rng, n=4, letters="ab"):
    """A random string of length n ≥ 1 over `letters`."""
    return {"s": "".join(rng.choice(letters) for _ in range(max(1, n)))}
