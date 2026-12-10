def generate(rng, n=4, top=3, ones=False):
    """n ≥ 1 numbers from 0 to top and a target reachable or not. ones=True: n ones and target 0 (or 1 if n is odd)."""
    n = max(1, n)
    if ones:
        return {"nums": [1] * n, "target": n % 2}
    nums = [rng.randint(0, top) for _ in range(n)]
    target = sum(x if rng.random() < 0.5 else -x for x in nums) + (rng.choice([0, 0, 1]))
    return {"nums": nums, "target": target}
