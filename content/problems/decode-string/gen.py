def generate(rng, n=3, depth=2):
    """A random valid encoded string with about n groups, nested up to `depth` levels."""
    def piece(d, budget):
        out = ""
        parts = rng.randint(1, 2)
        for _ in range(parts):
            if d < depth and budget[0] > 0 and rng.random() < 0.7:
                budget[0] -= 1
                k = rng.choice([1, 2, 3, 10, 12]) if rng.random() < 0.3 else rng.randint(1, 3)
                out += f"{k}[{piece(d + 1, budget)}]"
            else:
                out += "".join(rng.choice("abc") for _ in range(rng.randint(1, 2)))
        return out
    return {"s": piece(0, [max(1, n)])}
