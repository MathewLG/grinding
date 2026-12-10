def generate(rng, n=4, extra=None, judge=None):
    """n people; with probability 0.6 (or when judge=True) one of them is the judge. `extra` other trust pairs."""
    n = max(1, n)
    if judge is None:
        judge = rng.random() < 0.6
    pairs = set()
    j = rng.randint(1, n) if judge else 0
    if j:
        pairs.update((p, j) for p in range(1, n + 1) if p != j)
    elif n > 1 and rng.random() < 0.5:  # a near-judge: trusted by all but one
        j2 = rng.randint(1, n)
        others = [p for p in range(1, n + 1) if p != j2]
        others.pop(rng.randrange(len(others)))
        pairs.update((p, j2) for p in others)
    if extra is None:
        extra = rng.randint(0, n * 2)
    people = [p for p in range(1, n + 1) if p != j]
    tries = 0
    while len(people) > 1 and extra > 0 and tries < extra * 5:
        tries += 1
        a, b = rng.sample(people, 2)
        if (a, b) not in pairs:
            pairs.add((a, b))
            extra -= 1
    trust = [list(p) for p in pairs]
    rng.shuffle(trust)
    return {"n": n, "trust": trust}
