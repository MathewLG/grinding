NAMES = ["a", "b", "c", "d", "e", "f", "g", "h", "xy", "pq", "kk", "zed"]


def generate(rng, n=4, queries=5):
    """n equations over some of NAMES, consistent with hidden values; queries mix known, unlinked and unknown names."""
    n = max(1, min(n, 10))
    names = rng.sample(NAMES, min(len(NAMES), n + rng.randint(1, 2)))
    hidden = {x: rng.choice([0.25, 0.5, 1.0, 2.0, 4.0, 8.0]) for x in names}  # powers of 2: exact ratios
    pairs, used = [], set()
    tries = 0
    while len(pairs) < n and tries < 200:
        tries += 1
        a, b = rng.sample(names, 2)
        if (a, b) in used or (b, a) in used:
            continue
        used.add((a, b))
        pairs.append([a, b])
    values = [hidden[a] / hidden[b] for a, b in pairs]
    pool = sorted({x for p in pairs for x in p}) + ["unknown"]
    qs = [[rng.choice(pool), rng.choice(pool)] for _ in range(max(1, queries))]
    return {"equations": pairs, "values": values, "queries": qs}
