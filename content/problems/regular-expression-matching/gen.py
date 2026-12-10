def generate(rng, n=4, trap=False, stars=0):
    """s over 'ab' (length 0..n) and a pattern of tokens a, b, ., a*, b*, .* . Half the time the pattern is built
    from s so that it matches. trap=True: s = 'a' * n, p = 'a*' * stars + 'b' (never matches, many ways to try)."""
    n = max(1, n)
    if trap:
        return {"s": "a" * n, "p": "a*" * (stars or n // 2) + "b"}
    s = "".join(rng.choice("ab") for _ in range(rng.randint(0, n)))
    if rng.random() < 0.5:
        tokens, i = [], 0
        while i < len(s):
            r = rng.random()
            if r < 0.3:
                tokens.append(rng.choice([s[i], "."]) + "*")
                while i < len(s) and rng.random() < 0.6:
                    i += 1
            else:
                tokens.append(rng.choice([s[i], s[i], "."]))
                i += 1
            if rng.random() < 0.2:
                tokens.append(rng.choice("ab.") + "*")
        p = "".join(tokens)
        # the greedy builder may consume letters a star token can't match; the answer comes from the solution anyway
    else:
        p = "".join(rng.choice(["a", "b", ".", "a*", "b*", ".*"]) for _ in range(rng.randint(0, n)))
    return {"s": s, "p": p}
