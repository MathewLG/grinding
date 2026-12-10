def generate(rng, n=4, hi=12, tight=False):
    """n piles of 1..hi bananas and h ≥ n hours. tight=True sets h = n (the answer is max(piles))."""
    n = max(1, n)
    piles = [rng.randint(1, hi) for _ in range(n)]
    if tight:
        return {"piles": piles, "h": n}
    h = rng.randint(n, max(n, sum(piles) + 2))
    return {"piles": piles, "h": h}
