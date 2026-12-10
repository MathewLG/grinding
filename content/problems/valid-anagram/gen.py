import string


def generate(rng, n=8, anagram=None, alphabet=3):
    """Random lowercase s; t is a shuffle of s (anagram) or a near-miss. Small alphabets create repeats."""
    n = max(1, n)
    if anagram is None:
        anagram = rng.random() < 0.5
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    s = [rng.choice(letters) for _ in range(n)]
    t = s[:]
    rng.shuffle(t)
    if not anagram:
        choice = rng.random()
        if choice < 0.4:
            t[rng.randrange(n)] = "z"
        elif choice < 0.7:
            t.pop()
        else:
            t.append(rng.choice(letters))
    return {"s": "".join(s), "t": "".join(t)}
