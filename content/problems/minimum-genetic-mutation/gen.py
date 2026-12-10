def _mutate(rng, g):
    i = rng.randrange(len(g))
    return g[:i] + rng.choice([c for c in "ACGT" if c != g[i]]) + g[i + 1:]


def generate(rng, n=6):
    """A start gene, a bank of up to n genes (a mutation chain from start plus noise), and an end gene."""
    n = max(0, min(n, 10))
    start = "".join(rng.choice("ACGT") for _ in range(8))
    chain, g = [], start
    for _ in range(rng.randint(0, n)):
        g = _mutate(rng, g)
        if g != start and g not in chain:
            chain.append(g)
    bank = chain[:]
    while len(bank) < n and rng.random() < 0.6:
        x = _mutate(rng, rng.choice(bank or [start]))
        if x != start and x not in bank:
            bank.append(x)
    rng.shuffle(bank)
    roll = rng.random()
    if roll < 0.6 and bank:
        end = rng.choice(bank)
    elif roll < 0.8:
        end = _mutate(rng, rng.choice(bank or [start]))  # often one step away but missing from the bank
    elif roll < 0.9:
        end = start
    else:
        end = "".join(rng.choice("ACGT") for _ in range(8))
    if rng.random() < 0.2 and start not in bank and len(bank) < 10:
        bank.append(start)
    return {"startGene": start, "endGene": end, "bank": bank}
