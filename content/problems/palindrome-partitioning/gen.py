def generate(rng, n=4, alpha="ab"):
    """A string of n letters from a small alphabet (so palindromes are common)."""
    return {"s": "".join(rng.choice(alpha) for _ in range(max(1, n)))}
