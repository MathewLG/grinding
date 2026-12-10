def generate(rng, n=4, side=0, peak_last=False):
    """A side × side grid holding each of 0 .. side² - 1 once (side defaults to 1..min(n, 6)). peak_last=True puts
    the highest value in the bottom-right corner, so the answer is side² - 1."""
    side = side or rng.randint(1, max(1, min(n, 6)))
    vals = list(range(side * side))
    rng.shuffle(vals)
    if peak_last:
        vals.remove(side * side - 1)
        vals.append(side * side - 1)
    return {"grid": [vals[i * side:(i + 1) * side] for i in range(side)]}
