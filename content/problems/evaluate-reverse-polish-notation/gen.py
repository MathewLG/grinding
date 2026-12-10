def _apply(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    return int(a / b)


def generate(rng, n=5, lo=-9, hi=9, limit=10**6):
    """A valid RPN expression with n operands. Divisions never divide by zero and values stay within ±limit."""
    n = max(1, n)
    tokens, values, left = [], [], n
    while left or len(values) > 1:
        if left and (len(values) < 2 or rng.random() < 0.5):
            x = rng.randint(lo, hi)
            tokens.append(str(x))
            values.append(x)
            left -= 1
            continue
        b, a = values.pop(), values.pop()
        ops = [op for op in "+-*/" if not (op == "/" and b == 0)]
        rng.shuffle(ops)
        for op in ops:
            r = _apply(op, a, b)
            if abs(r) <= limit:
                break
        else:
            op, r = "-", a - b
        tokens.append(op)
        values.append(r)
    return {"tokens": tokens}
