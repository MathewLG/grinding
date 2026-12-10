def generate(rng, n=4, trap=False):
    """A string of length n over 'ab' and 2-4 short words over 'ab'. trap=True: 'a' * (n - 1) + 'b' with the words
    'a', 'aa', 'aaa', 'aaaa' (no split exists, and naive recursion tries them all)."""
    n = max(1, n)
    if trap:
        return {"s": "a" * (n - 1) + "b", "wordDict": ["a", "aa", "aaa", "aaaa"]}
    words = set()
    while len(words) < rng.randint(2, 4):
        words.add("".join(rng.choice("ab") for _ in range(rng.randint(1, 3))))
    words = sorted(words)
    parts, total = [], 0
    while total < n:  # build s from words so that True answers are common, then maybe spoil it
        w = rng.choice(words)
        parts.append(w)
        total += len(w)
    s = "".join(parts)[:n]
    if rng.random() < 0.3:
        i = rng.randrange(len(s))
        s = s[:i] + ("a" if s[i] == "b" else "b") + s[i + 1:]
    return {"s": s, "wordDict": words}
