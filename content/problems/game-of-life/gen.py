def generate(rng, n=4, m=0, p=0.4):
    """An n × m board (m from 1 to 5 when 0), each cell alive with probability p."""
    n = max(1, n)
    m = m or rng.randint(1, 5)
    return {"board": [[1 if rng.random() < p else 0 for _ in range(m)] for _ in range(n)]}
