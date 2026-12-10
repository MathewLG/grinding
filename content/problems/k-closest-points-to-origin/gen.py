def generate(rng, n=6, k=0, lo=-10**4, hi=10**4):
    """n points and a k for which the answer is unique (the kth and (k+1)th distances differ)."""
    n = max(1, n)
    while True:
        pts = [[rng.randint(lo, hi), rng.randint(lo, hi)] for _ in range(n)]
        kk = k or rng.randint(1, n)
        kk = min(kk, n)
        d = sorted(x * x + y * y for x, y in pts)
        if kk == n or d[kk - 1] != d[kk]:
            return {"points": pts, "k": kk}
