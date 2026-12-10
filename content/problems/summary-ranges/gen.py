def generate(rng, n=6, lo=-10, gap=3):
    """n sorted distinct integers made of runs of consecutive values separated by gaps."""
    nums, x = [], lo
    for _ in range(max(0, n)):
        nums.append(x)
        x += 1 if rng.random() < 0.6 else rng.randint(2, max(2, gap))
    return {"nums": nums}
