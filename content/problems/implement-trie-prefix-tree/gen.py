def _word(rng, lo, hi, alpha):
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def generate(rng, n=8, heavy=False, alpha="abc"):
    """An operation sequence. heavy=True: n inserts of 8-letter words, then n mixed queries."""
    n = max(1, n)
    ops, args = ["Trie"], [[]]
    if heavy:
        words = [_word(rng, 8, 8, "abcdefghij") for _ in range(n)]
        for w in words:
            ops.append("insert"); args.append([w])
        for _ in range(n):
            w = rng.choice(words)
            k = rng.random()
            if k < 0.2:
                ops.append("search"); args.append([w])
            elif k < 0.3:
                ops.append("startsWith"); args.append([w[:rng.randint(1, 8)]])
            else:  # mostly misses: a list scan has to read every word to be sure
                ops.append("search" if k < 0.65 else "startsWith"); args.append([_word(rng, 8, 8, "abcdefghij")])
        return {"ops": ops, "args": args}
    words = []
    while len(ops) < n + 1:
        r = rng.random()
        if r < 0.4 or not words:
            w = _word(rng, 1, 4, alpha)
            words.append(w)
            ops.append("insert"); args.append([w])
        elif r < 0.7:
            w = rng.choice(words) if rng.random() < 0.6 else _word(rng, 1, 4, alpha)
            ops.append("search"); args.append([w if rng.random() < 0.7 else w[:max(1, len(w) - 1)]])
        else:
            w = rng.choice(words)
            ops.append("startsWith"); args.append([w[:rng.randint(1, len(w))] if rng.random() < 0.8 else _word(rng, 1, 3, alpha)])
    return {"ops": ops, "args": args}
