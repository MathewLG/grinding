def generate(rng, n=4, letters=0, length=0, broken=-1.0):
    """n words over the first `letters` letters (default 2..4), sorted by a random alien order. With probability
    `broken` (default 0.25) the list is spoiled: two words swapped, or a word placed before its own prefix."""
    k = letters or rng.randint(2, 4)
    alpha = list("abcdefghijklmnopqrstuvwxyz"[:k])
    rng.shuffle(alpha)
    rank = {ch: i for i, ch in enumerate(alpha)}
    top = length or 3
    words = sorted({"".join(rng.choice(alpha) for _ in range(rng.randint(1, top))) for _ in range(max(1, n))},
                   key=lambda w: [rank[ch] for ch in w])
    if len(words) >= 2 and rng.random() < (0.25 if broken < 0 else broken):
        i = rng.randrange(len(words) - 1)
        if rng.random() < 0.5:
            words[i], words[i + 1] = words[i + 1], words[i]
        else:
            words.insert(i, words[i] + rng.choice(alpha))
    return {"words": words}
