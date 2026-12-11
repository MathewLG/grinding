def generate(rng, n=5, budget=None, maxlen=4):
    """n binary strings of length 1..maxlen, and limits m (zeros) and n (ones)."""
    count = max(1, n)
    strs = ["".join(rng.choice("01") for _ in range(rng.randint(1, maxlen))) for _ in range(count)]
    hi = budget if budget is not None else max(1, count)
    return {"strs": strs, "m": rng.randint(0, hi) if budget is None else budget, "n": rng.randint(0, hi) if budget is None else budget}
