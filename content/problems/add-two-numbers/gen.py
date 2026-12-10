def generate(rng, n=4, carry_heavy=False):
    """Two numbers as reversed digit lists, with about n digits in total. No leading zeros (the number 0 is [0])."""
    n = max(2, n)
    k = rng.randint(1, n - 1)

    def number(size):
        if carry_heavy:
            return [9] * size
        digits = [rng.randint(0, 9) for _ in range(size)]
        if size > 1 and digits[-1] == 0:
            digits[-1] = rng.randint(1, 9)
        return digits
    return {"l1": number(k), "l2": number(n - k)}
