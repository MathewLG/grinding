def generate(rng, n=6, fives=0.5):
    """n bills; 5s with probability `fives`, the rest split between 10s and 20s.
    Half the time the queue opens with a run of 5s and continues mostly with 10s: the case where paying 15 well matters."""
    n = max(1, n)
    if rng.random() < 0.5:
        k = rng.randint(1, max(1, n // 2))
        return {"bills": [5] * k + [rng.choice([10, 10, 20, 5]) for _ in range(n - k)]}
    return {"bills": [5 if rng.random() < fives else rng.choice([10, 20]) for _ in range(n)]}
