AIRPORTS = ["JFK", "ATL", "BOS", "LAX", "MIA", "ORD", "SEA", "SFO"]


def generate(rng, n=4, airports=0):
    """n tickets forming a random trip that starts at JFK (so a valid itinerary always exists), shuffled.
    For n > 8 extra three-letter airports are invented; `airports` caps how many are used."""
    names = AIRPORTS[:]
    while len(names) < max(airports, 8):
        name = "".join(rng.choice("ABCDEFGHIKLMNOPRSTUVWXYZ") for _ in range(3))
        if name not in names:
            names.append(name)
    k = airports or rng.randint(2, min(len(AIRPORTS), max(2, n)))
    pool = names[:k]
    cur, tickets = "JFK", []
    for _ in range(max(1, n)):
        nxt = rng.choice([x for x in pool if x != cur])
        tickets.append([cur, nxt])
        cur = nxt
    rng.shuffle(tickets)
    return {"tickets": tickets}
