def generate(rng, n=6):
    """An integer with up to n digits: often a palindrome, sometimes negative or ending in 0."""
    n = max(1, n)
    half = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, (n + 1) // 2)))
    roll = rng.random()
    if roll < 0.5:
        digits = half + (half[::-1] if rng.random() < 0.5 else half[-2::-1])
        x = int(digits.lstrip("0") or "0")
    else:
        x = rng.randint(0, 10 ** n)
    if rng.random() < 0.15:
        x *= 10
    if rng.random() < 0.15:
        x = -x
    return {"x": x}
