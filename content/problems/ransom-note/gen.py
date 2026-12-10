import string


def generate(rng, n=6, m=None, alphabet=3, possible=None):
    """A magazine of m letters and a note of n letters drawn from it (possible) or needing one letter too many."""
    n = max(1, n)
    m = max(n, m if m is not None else n + rng.randint(0, 3))
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]
    magazine = [rng.choice(letters) for _ in range(m)]
    note = rng.sample(magazine, n)
    if possible is None:
        possible = rng.random() < 0.5
    if not possible:
        ch = rng.choice(letters + "z")
        need = note.count(ch) + 1
        have = magazine.count(ch)
        note = [c for c in note if c != ch] + [ch] * max(need, have + 1)
        rng.shuffle(note)
    return {"ransomNote": "".join(note), "magazine": "".join(magazine)}
