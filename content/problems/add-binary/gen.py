def generate(rng, n=6):
    """Two binary strings of lengths 1..n without leading zeros (except "0")."""
    def num(k):
        if k == 1:
            return rng.choice("01")
        return "1" + "".join(rng.choice("01") for _ in range(k - 1))
    n = max(1, n)
    return {"a": num(rng.randint(1, n)), "b": num(rng.randint(1, n))}
