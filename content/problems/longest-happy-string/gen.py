def generate(rng, n=4, skew=None):
    n = max(1, n)
    vals = [rng.randint(0, n) for _ in range(3)]
    if skew is None:
        skew = rng.random() < 0.5
    if skew:
        vals[rng.randrange(3)] = rng.randint(n, 3 * n + 2)
    if sum(vals) == 0:
        vals[0] = 1
    return {"a": vals[0], "b": vals[1], "c": vals[2]}
