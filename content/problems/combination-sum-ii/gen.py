def generate(rng, n=4, target=0, hi=0):
    """n candidates with many repeats (values 1..hi) and a target."""
    n = max(1, n)
    hi = hi or max(2, min(8, n))
    cands = [rng.randint(1, hi) for _ in range(n)]
    return {"candidates": cands, "target": target or rng.randint(1, max(2, sum(cands) // 2))}
