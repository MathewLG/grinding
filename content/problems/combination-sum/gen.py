def generate(rng, n=3, target=0, lo=2, hi=0):
    """n distinct candidates in lo..hi and a target (the answer may be empty)."""
    hi = hi or max(lo + n, 12)
    n = max(1, min(n, hi - lo + 1))
    cands = rng.sample(range(lo, hi + 1), n)
    return {"candidates": cands, "target": target or rng.randint(1, 3 * hi // 2)}
