def generate(rng, n=4, disjoint=False):
    """Two words of length 0..n over 'abc'. disjoint=True: 'a' * n and 'b' * n."""
    n = max(1, n)
    if disjoint:
        return {"word1": "a" * n, "word2": "b" * n}
    word = lambda: "".join(rng.choice("abc") for _ in range(rng.randint(0, n)))
    return {"word1": word(), "word2": word()}
