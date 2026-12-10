def generate(rng, n=8, size=0, valid=False, spread=10):
    """About n cards made of runs of length size (1-4 when 0); unless valid, one card may be nudged to break a run."""
    size = size or rng.randint(1, 4)
    hand = []
    for _ in range(max(1, n // size)):
        s = rng.randint(0, spread)
        hand.extend(range(s, s + size))
    if not valid and rng.random() < 0.5:
        hand[rng.randrange(len(hand))] += rng.choice([-1, 1])
    rng.shuffle(hand)
    return {"hand": hand, "groupSize": size}
