def generate(rng, n=5, last=False):
    """0..n with one number removed (n itself with last), shuffled."""
    n = max(1, n)
    gone = n if last else rng.randint(0, n)
    nums = [k for k in range(n + 1) if k != gone]
    rng.shuffle(nums)
    return {"nums": nums}
