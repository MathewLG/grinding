def generate(rng, n=3, m=0, p=0.2):
    """An n × m matrix (m from 1 to 4 when 0) of numbers from 1 to 9, each cell 0 with probability p."""
    n = max(1, n)
    m = m or rng.randint(1, 4)
    return {"matrix": [[0 if rng.random() < p else rng.randint(1, 9) for _ in range(m)] for _ in range(n)]}
