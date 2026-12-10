def generate(rng, n=8, palindrome=None):
    """A string of letters/digits with random case and punctuation; a palindrome (ignoring those) or a near-miss."""
    n = max(1, n)
    if palindrome is None:
        palindrome = rng.random() < 0.6
    chars = "ab1c"
    half = [rng.choice(chars) for _ in range((n + 1) // 2)]
    core = half + half[::-1][n % 2:]
    if not palindrome and len(core) >= 2:
        i = rng.randrange(len(core) // 2)
        core[i] = "x" if core[i] != "x" else "y"
    out = []
    for c in core:
        out.append(c.upper() if rng.random() < 0.4 else c)
        if rng.random() < 0.3:
            out.append(rng.choice(" ,.:!-"))
    return {"s": "".join(out)}
