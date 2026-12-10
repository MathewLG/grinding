def _roman(num):
    out = []
    for v, sym in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
                   (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while num >= v:
            out.append(sym)
            num -= v
    return "".join(out)


def generate(rng, n=4, hi=3999):
    """A valid Roman numeral for a number in 1..hi; often one with subtractive pairs (4s and 9s)."""
    x = rng.randint(1, hi)
    if rng.random() < 0.4:
        x = int("".join(rng.choice("49") for _ in range(rng.randint(1, 3))))
    return {"s": _roman(x)}
