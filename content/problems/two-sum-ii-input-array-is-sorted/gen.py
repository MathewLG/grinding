def _pairs(nums, target):
    count, seen = 0, {}
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def generate(rng, n=8, lo=-20, hi=20, last=False):
    """A sorted list with exactly one pair summing to target. last=True puts the pair at the end
    (the two largest values), which is the worst case for the nested-loop brute force."""
    n = max(2, n)
    if last or hi - lo < 2 * n:
        nums = sorted(rng.sample(range(lo, max(hi, lo + 2 * n) + 1), n))
        return {"numbers": nums, "target": nums[-1] + nums[-2]}
    for _ in range(100):
        nums = sorted(rng.randint(lo, hi) for _ in range(n))
        i, j = sorted(rng.sample(range(n), 2))
        target = nums[i] + nums[j]
        if _pairs(nums, target) == 1:
            return {"numbers": nums, "target": target}
    nums = sorted(rng.sample(range(lo, hi + 1), n))
    return {"numbers": nums, "target": nums[-1] + nums[-2]}
