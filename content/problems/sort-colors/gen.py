def generate(rng, n=6, reverse=False):
    n = max(1, n)
    nums = [rng.randint(0, 2) for _ in range(n)]
    if reverse:
        nums.sort(reverse=True)
    return {"nums": nums}
