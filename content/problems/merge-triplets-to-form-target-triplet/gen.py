def generate(rng, n=6, hi=5, trap=False):
    """n triplets with values from 1 to hi and a target from 1 to hi; with trap, no triplet reaches target[2]."""
    n = max(1, n)
    target = [rng.randint(1, hi) for _ in range(3)]
    if trap:
        target = [hi, hi, hi]
        return {"triplets": [[rng.randint(1, hi), rng.randint(1, hi), rng.randint(1, hi - 1)] for _ in range(n)],
                "target": target}
    return {"triplets": [[rng.randint(1, hi) for _ in range(3)] for _ in range(n)], "target": target}
