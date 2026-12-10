def generate(rng, n=8, big=False):
    """n jump lengths from 0 to 3 (or long jumps from n/2 to n when big)."""
    n = max(1, n)
    if big:
        return {"nums": [rng.randint(n // 2, n) for _ in range(n)]}
    return {"nums": [rng.randint(0, 3) for _ in range(n)]}
