def visualize(v, nums, target):
    v.array("nums", nums)
    ways = {0: 1}
    view = dict(ways)
    M = "ways (sum → sign choices)"
    v.map(M, view)
    v.step(at="ways = {0: 1}", say="Before any number, the only sum is 0, reached one way (no signs chosen yet).")
    for i, x in enumerate(nums):
        nxt = {}
        for s, count in ways.items():
            nxt[s + x] = nxt.get(s + x, 0) + count
            nxt[s - x] = nxt.get(s - x, 0) + count
        merged = [s for s in nxt if sum(1 for t in ways if t + x == s) + sum(1 for t in ways if t - x == s) > 1]
        ways = nxt
        view.clear()
        view.update(dict(sorted(ways.items())))
        v.step(at="ways = nxt  # different", say=f"Number {x}: every sum s becomes s + {x} and s − {x}."
               + (f" Sums {', '.join(map(str, sorted(merged)))} are reached from two directions, so their counts add up."
                  if merged else "") + f" {len(ways)} distinct sums now.",
               pointers={"nums": {"x": i}}, marks={M: {s: "insert" for s in merged}})
    ans = ways.get(target, 0)
    v.step(at="return ways.get(target, 0)", say=f"{ans} sign choice" + ("" if ans == 1 else "s") + f" give {target}.",
           marks={M: {target: "match"} if target in ways else {}})
    return ans
