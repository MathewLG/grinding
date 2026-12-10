def generate(rng, n=8, valid=None, nested=False):
    """Bracket strings. nested=True gives the deepest valid nesting (worst case for repeated-replace)."""
    n = max(1, n)
    opens, closes = "([{", ")]}"
    if nested:
        half = [rng.randrange(3) for _ in range(n // 2)]
        return {"s": "".join(opens[k] for k in half) + "".join(closes[k] for k in reversed(half))}
    if valid is None:
        valid = rng.random() < 0.5
    out, stack = [], []
    for _ in range(n):
        if stack and (rng.random() < 0.5):
            out.append(closes[stack.pop()])
        else:
            k = rng.randrange(3)
            stack.append(k)
            out.append(opens[k])
    if valid:
        out += [closes[k] for k in reversed(stack)]
    elif out:
        i = rng.randrange(len(out))
        out[i] = rng.choice(opens + closes)
    return {"s": "".join(out)}
