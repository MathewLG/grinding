from itertools import product


def generate(rng, n=4, length=3, letters=3, full=False):
    """n distinct words of the given length over the first `letters` letters, a begin word and an end word.
    full=True: every possible word, begin 'aa..a' and end the last word (the BFS explores everything)."""
    alpha = "abcdefghijklmnopqrstuvwxyz"[:letters]
    every = ["".join(t) for t in product(alpha, repeat=length)]
    if full:
        return {"beginWord": every[0], "endWord": every[-1], "wordList": every[1:]}
    words = rng.sample(every, min(len(every), max(1, n) + 1))
    begin, words = words[0], words[1:]
    end = rng.choice(words) if rng.random() < 0.8 else rng.choice([w for w in every if w != begin])
    return {"beginWord": begin, "endWord": end, "wordList": words}
