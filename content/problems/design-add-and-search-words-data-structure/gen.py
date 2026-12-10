def _word(rng, lo, hi, alpha):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def _pattern(rng, w, dots):
    return "".join("." if rng.random() < dots else c for c in w)


def generate(rng, n=8, heavy=False, alpha="abc"):
    """An operation sequence. heavy=True: n words of 8 letters, then n searches, most of them misses."""
    n = max(1, n)
    ops, args = ["WordDictionary"], [[]]
    if heavy:
        A = "abcdefghij"
        words = [_word(rng, 8, 8, A) for _ in range(n)]
        for w in words:
            ops.append("addWord"); args.append([w])
        for _ in range(n):
            k = rng.random()
            w = rng.choice(words) if k < 0.3 else _word(rng, 8, 8, A)
            ops.append("search"); args.append([_pattern(rng, w, 0.1)])
        return {"ops": ops, "args": args}
    words = []
    while len(ops) < n + 1:
        if rng.random() < 0.45 or not words:
            w = _word(rng, 1, 3, alpha)
            words.append(w)
            ops.append("addWord"); args.append([w])
        else:
            w = rng.choice(words) if rng.random() < 0.7 else _word(rng, 1, 3, alpha)
            if rng.random() < 0.2:
                w = w[:-1] or w
            ops.append("search"); args.append([_pattern(rng, w, 0.35)])
    return {"ops": ops, "args": args}
