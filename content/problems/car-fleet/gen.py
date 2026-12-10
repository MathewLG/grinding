def generate(rng, n=5, target=12, max_speed=4, fast_front=False):
    """n cars at distinct positions in [0, target) with speeds 1..max_speed.
    fast_front=True: speeds increase toward the front, so every car is its own fleet (worst case for the brute force)."""
    n = max(1, min(n, target))
    position = rng.sample(range(target), n)
    speed = [rng.randint(1, max_speed) for _ in range(n)]
    if fast_front:
        order = sorted(range(n), key=lambda i: position[i])
        for rank, i in enumerate(order):
            speed[i] = 2 * rank + 1
            position[i] = rank * 2
    return {"target": target, "position": position, "speed": speed}
