def generate(rng, n=8, lo=30, hi=40, falling=False):
    """n temperatures in lo..hi. falling=True: non-increasing (no day ever gets warmer)."""
    n = max(1, n)
    temps = [rng.randint(lo, hi) for _ in range(n)]
    if falling:
        temps.sort(reverse=True)
    return {"temperatures": temps}
