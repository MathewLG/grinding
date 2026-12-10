import string


def generate(rng, n=4, roots=None, alphabet=3, maxlen=4):
    letters = string.ascii_lowercase[:max(1, min(26, alphabet))]

    def word(lo, hi):
        return "".join(rng.choice(letters) for _ in range(rng.randint(lo, hi)))

    k = roots if roots is not None else max(1, n // 2 + 1)
    dictionary = sorted({word(1, max(1, maxlen - 1)) for _ in range(k)})
    words = []
    for _ in range(max(1, n)):
        if rng.random() < 0.6:
            words.append(rng.choice(dictionary) + word(0, 3))
        else:
            words.append(word(1, maxlen + 2))
    return {"dictionary": dictionary, "sentence": " ".join(words)}
