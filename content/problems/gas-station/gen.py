def generate(rng, n=8, trap=False):
    """n stations with gas and cost from 0 to 5; with trap, every start except the last runs dry near the end."""
    n = max(1, n)
    if trap and n >= 2:
        gas, cost = [1] * n, [1] * n
        cost[n - 2] = 2
        gas[n - 1] = 2
        return {"gas": gas, "cost": cost}
    return {"gas": [rng.randint(0, 5) for _ in range(n)], "cost": [rng.randint(0, 5) for _ in range(n)]}
