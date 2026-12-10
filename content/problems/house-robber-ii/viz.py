def visualize(v, nums):
    n = len(nums)
    v.array("nums (a circle: house 0 and house n - 1 are neighbors)", nums)
    N = "nums (a circle: house 0 and house n - 1 are neighbors)"
    if n == 1:
        v.step(at="return nums[0]  # one house", say=f"Only one house: rob it for {nums[0]}.", marks={N: {0: "hit"}})
        return nums[0]
    results = []
    for label, lo, hi in (("without house 0", 1, n), (f"without house {n - 1}", 0, n - 1)):
        prev, cur = 0, 0
        v.step(at="def line(self, houses", say=f"Because house 0 and house {n - 1} touch, at most one of them is robbed. "
               f"Case: solve the row {label}, houses {lo}..{hi - 1}.",
               marks={N: {i: ("skip" if i < lo or i >= hi else "active") for i in range(n)}}, vars={"prev": 0, "cur": 0})
        for i in range(lo, hi):
            x = nums[i]
            skip, take = cur, prev + x
            prev, cur = cur, max(skip, take)
            v.step(at="prev, cur = cur, max(cur, prev + x)", say=f"House {i} ({x}): skip keeps {skip}, rob gives {take}. "
                   f"Best so far {cur}.", pointers={N: {"i": i}}, vars={"prev": prev, "cur": cur},
                   marks={N: {j: "skip" for j in range(n) if j < lo or j >= hi} | {i: "hit" if take > skip else "skip"}})
        results.append(cur)
    ans = max(results)
    v.step(at="return max(self.line(nums[1:])", say=f"Without house 0: {results[0]}. Without house {n - 1}: "
           f"{results[1]}. The answer is the larger, {ans}.")
    return ans
