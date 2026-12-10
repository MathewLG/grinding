def generate(rng, n=8, trap=False):
    """n characters from '(', ')' and '*'; with trap, n stars followed by n + 1 '(' (never valid)."""
    if trap:
        return {"s": "*" * n + "(" * (n + 1)}
    return {"s": "".join(rng.choice("(()*") for _ in range(max(1, n)))}
