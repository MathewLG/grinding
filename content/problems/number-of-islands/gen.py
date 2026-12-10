def generate(rng, n=4, rows=0, cols=0, land=0.5):
    """A rows × cols grid of '1' (land, with probability `land`) and '0'. Default size about n × n."""
    rows = rows or rng.randint(1, max(1, n))
    cols = cols or rng.randint(1, max(1, n))
    return {"grid": [["1" if rng.random() < land else "0" for _ in range(cols)] for _ in range(rows)]}
