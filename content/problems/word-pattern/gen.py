import string


def generate(rng, n=6, alphabet=3, match=None):
    """A pattern over a small alphabet and a sentence that follows it (or nearly does)."""
    n = max(1, n)
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    pattern = [rng.choice(letters) for _ in range(n)]
    pool = ["dog", "cat", "fish", "bird", "cow", "ant", "bee", "elk", "fox", "gnu", "hen", "owl", "pig", "ram", "yak",
            "bat", "eel", "jay", "kid", "lynx", "mole", "newt", "orca", "puma", "quail", "rook"]
    words = rng.sample(pool, len(letters))
    rename = dict(zip(letters, words))
    sentence = [rename[c] for c in pattern]
    if match is None:
        match = rng.random() < 0.5
    if not match:
        r = rng.random()
        i = rng.randrange(n)
        if r < 0.4:
            sentence[i] = rng.choice(words + ["zebra"])
        elif r < 0.7:
            sentence[i] = sentence[rng.randrange(n)]
        elif r < 0.85:
            sentence.append(rng.choice(words))
        elif n > 1:
            sentence.pop()
    return {"pattern": "".join(pattern), "s": " ".join(sentence)}
