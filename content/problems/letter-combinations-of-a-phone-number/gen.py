def generate(rng, n=2):
    """n digits from 2-9; for small n the length is random in 0..n, so the empty input shows up too."""
    k = rng.randint(0, n) if n <= 4 else n
    return {"digits": "".join(rng.choice("23456789") for _ in range(max(0, k)))}
