def generate(rng, n=8, length=4, alphabet=4, groups=None):
    """n lowercase words. Words are shuffles of a few base words, so real groups appear."""
    n = max(1, n)
    letters = "abcdefghijklmnopqrstuvwxyz"[:max(1, alphabet)]
    if groups is None:
        groups = max(1, n // 3)
    bases = ["".join(rng.choice(letters) for _ in range(rng.randint(0, length))) for _ in range(groups)]
    words = []
    for _ in range(n):
        w = list(rng.choice(bases))
        rng.shuffle(w)
        words.append("".join(w))
    return {"strs": words}
