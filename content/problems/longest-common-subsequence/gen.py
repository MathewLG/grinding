def generate(rng, n=4, letters="abc", disjoint=False):
    """Two random strings of length 1..n over `letters`. disjoint=True: 'a' * n and 'b' * n (nothing in common)."""
    n = max(1, n)
    if disjoint:
        return {"text1": "a" * n, "text2": "b" * n}
    word = lambda: "".join(rng.choice(letters) for _ in range(rng.randint(1, n)))
    return {"text1": word(), "text2": word()}
