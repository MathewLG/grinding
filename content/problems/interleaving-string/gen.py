def generate(rng, n=4, trap=False):
    """Two random strings over 'ab' of length 0..n and s3: a random interleaving (sometimes spoiled or resized).
    trap=True: s1 = s2 = 'a' * n and s3 = 'a' * (2n - 1) + 'b' (no interleaving, every split looks promising)."""
    n = max(1, n)
    if trap:
        return {"s1": "a" * n, "s2": "a" * n, "s3": "a" * (2 * n - 1) + "b"}
    s1 = "".join(rng.choice("ab") for _ in range(rng.randint(0, n)))
    s2 = "".join(rng.choice("ab") for _ in range(rng.randint(0, n)))
    i = j = 0
    out = []
    while i < len(s1) or j < len(s2):
        if j == len(s2) or (i < len(s1) and rng.random() < 0.5):
            out.append(s1[i])
            i += 1
        else:
            out.append(s2[j])
            j += 1
    s3 = "".join(out)
    r = rng.random()
    if r < 0.2 and s3:
        k = rng.randrange(len(s3))
        s3 = s3[:k] + ("a" if s3[k] == "b" else "b") + s3[k + 1:]
    elif r < 0.3:
        s3 += rng.choice("ab")
    return {"s1": s1, "s2": s2, "s3": s3}
