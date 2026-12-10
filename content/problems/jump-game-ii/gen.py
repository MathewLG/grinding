def generate(rng, n=8, big=False):
    """n jump lengths from 1 to 3 (or from n/2 to n when big), so the end is always reachable."""
    n = max(1, n)
    if big:
        return {"nums": [rng.randint(max(1, n // 2), n) for _ in range(n)]}
    return {"nums": [rng.randint(1, 3) for _ in range(n)]}
