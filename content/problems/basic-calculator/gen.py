def generate(rng, n=4, depth=None):
    """A valid expression with about n numbers. depth=d builds d nested groups (perf)."""
    if depth:
        return {"s": "(" * depth + "1" + "+1)" * depth}

    def expr(budget, d):
        parts = []
        terms = rng.randint(1, 3)
        for t in range(terms):
            op = ("-" if rng.random() < 0.3 else "") if t == 0 else rng.choice(["+", "-"])
            if d < 3 and budget[0] > 1 and rng.random() < 0.4:
                inner = expr(budget, d + 1)
                term = f"({inner})"
            else:
                budget[0] -= 1
                term = str(rng.choice([rng.randint(0, 9), rng.randint(10, 120)]))
            sp = " " if rng.random() < 0.3 else ""
            parts.append(f"{op}{sp}{term}")
        return (" " if rng.random() < 0.3 else "").join(parts)

    return {"s": expr([max(1, n)], 0)}
