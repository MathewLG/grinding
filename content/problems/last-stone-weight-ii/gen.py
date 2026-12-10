def generate(rng, n=5, hi=20):
    """n stone weights in 1..hi."""
    return {"stones": [rng.randint(1, hi) for _ in range(max(1, n))]}
