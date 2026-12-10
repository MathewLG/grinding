def generate(rng, n=6, rising=False):
    """Neighbouring values always differ. rising=True is strictly increasing (the peak is the last index)."""
    n = max(1, n)
    if rising:
        return {"nums": list(range(n))}
    nums = [rng.randint(0, 9)]
    for _ in range(n - 1):
        x = rng.randint(0, 9)
        while x == nums[-1]:
            x = rng.randint(0, 9)
        nums.append(x)
    return {"nums": nums}
