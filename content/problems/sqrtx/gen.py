def generate(rng, n=6, x=None, square=None):
    """x around n² (n is the size of the root). square=True picks a perfect square."""
    if x is not None:
        return {"x": x}
    n = max(0, n)
    root = rng.randint(0, n * 3)
    if square is None:
        square = rng.random() < 0.4
    return {"x": root * root if square else root * root + rng.randint(0, 2 * root)}
