import string


def generate(rng, n=6, alphabet=3):
    """Words that often extend each other one letter at a time, plus some that skip a step."""
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    words = set()
    while len(words) < max(1, n):
        if words and rng.random() < 0.6:
            base = rng.choice(sorted(words))
            words.add(base + rng.choice(letters))
        else:
            words.add("".join(rng.choice(letters) for _ in range(rng.randint(1, 3))))
    out = sorted(words)
    rng.shuffle(out)
    return {"words": out}
