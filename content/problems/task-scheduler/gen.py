def generate(rng, n=6, types=0, cool=-1):
    """n tasks over `types` letters (skewed counts), and a cooldown."""
    n = max(1, n)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[: (types or rng.randint(1, min(6, n)))]
    weights = [rng.randint(1, 6) for _ in letters]
    tasks = rng.choices(letters, weights=weights, k=n)
    return {"tasks": tasks, "n": cool if cool >= 0 else rng.randint(0, 4)}
