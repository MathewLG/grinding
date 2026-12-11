import string


def generate(rng, n=10, rows=None):
    """A string of n letters and a row count: `rows` if given, else 1..n+1 (one row and more rows than letters included)."""
    s = "".join(rng.choice(string.ascii_uppercase) for _ in range(max(1, n)))
    num_rows = rows if rows is not None else rng.choice([1, 2, rng.randint(1, len(s) + 1)])
    return {"s": s, "numRows": num_rows}
