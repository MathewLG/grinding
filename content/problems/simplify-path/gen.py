def generate(rng, n=5):
    n = max(1, n)
    pieces = []
    for _ in range(n):
        pieces.append(rng.choice(["a", "b", "c", ".", "..", "...", "", "x.y", ".hidden"]))
    path = "/" + "/".join(pieces)
    if rng.random() < 0.3:
        path += "/"
    return {"path": path}
