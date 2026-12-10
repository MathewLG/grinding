def generate(rng, n=4, density=0.2):
    """An n × n board; each square except the first and last holds a snake or ladder with probability `density`."""
    n = max(2, n)
    board = [[-1] * n for _ in range(n)]
    for s in range(2, n * n):
        if rng.random() < density:
            dest = rng.randint(1, n * n)
            while dest == s:
                dest = rng.randint(1, n * n)
            r, c = divmod(s - 1, n)
            col = c if r % 2 == 0 else n - 1 - c
            board[n - 1 - r][col] = dest
    if n * n >= 9 and rng.random() < 0.25:  # a wall of six snakes: often makes the last square unreachable
        k = rng.randint(2, n * n - 6)
        for s in range(k, k + 6):
            r, c = divmod(s - 1, n)
            col = c if r % 2 == 0 else n - 1 - c
            board[n - 1 - r][col] = rng.randint(1, k - 1)
    return {"board": board}
