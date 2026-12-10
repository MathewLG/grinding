def generate(rng, n=8, m=None, alphabet=3, plant=None):
    """s2 of length n and s1 of length m over a small alphabet. plant=True hides a shuffled s1 inside s2;
    plant=False guarantees no permutation of s1 appears (used for the perf test)."""
    letters = "abcdefghijklmnopqrstuvwxyz"[:max(1, alphabet)]
    n = max(1, n)
    if m is None:
        m = rng.randint(1, max(1, min(n, 4)))
    if plant is None:
        plant = rng.choice([True, "random"])
    if plant is False:
        # s1 uses a letter that s2 never contains.
        s2 = "".join(rng.choice(letters[:-1] or "a") for _ in range(n))
        s1 = "".join(rng.choice(letters[:-1] or "a") for _ in range(max(0, m - 1))) + "z"
        return {"s1": s1, "s2": s2}
    s1 = "".join(rng.choice(letters) for _ in range(m))
    s2 = [rng.choice(letters) for _ in range(n)]
    if plant is True and m <= n:
        at = rng.randint(0, n - m)
        perm = list(s1)
        rng.shuffle(perm)
        s2[at:at + m] = perm
    return {"s1": s1, "s2": "".join(s2)}
