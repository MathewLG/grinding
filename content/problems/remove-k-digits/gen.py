def generate(rng, n=6, k=None, increasing=False, zeros=0.2):
    n = max(1, n)
    if increasing:
        num = "".join(str(1 + (i * 9) // n) for i in range(n))
    else:
        num = "".join("0" if rng.random() < zeros else str(rng.randint(1, 9)) for _ in range(n))
        if num[0] == "0" and n > 1:
            num = str(rng.randint(1, 9)) + num[1:]
        if n == 1:
            num = str(rng.randint(0, 9))
    if k is None:
        k = rng.randint(1, n)
    return {"num": num, "k": k}
