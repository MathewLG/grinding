def generate(rng, n=3, m=0):
    """num1 with n digits and num2 with m digits (1-3 when 0), no leading zeros; sometimes a "0"."""
    def number(k):
        return str(rng.randint(1, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(k - 1))

    m = m or rng.randint(1, 3)
    a, b = number(max(1, n)), number(m)
    if rng.random() < 0.1:
        a = "0"
    return {"num1": a, "num2": b}
