def generate(rng, n=4, nines=False):
    """n digits without a leading zero; with nines, all digits are 9 (or a random run of 9s at the end)."""
    n = max(1, n)
    if nines:
        return {"digits": [9] * n}
    digits = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(n - 1)]
    k = rng.randint(0, n)
    for i in range(n - k, n):
        digits[i] = 9
    return {"digits": digits}
