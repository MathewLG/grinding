def visualize(v, nums):
    total = sum(nums)
    v.array("nums", nums)
    if total % 2:
        v.step(at="return False  # an odd total", say=f"The total is {total}, which is odd: two equal halves are impossible.")
        return False
    target = total // 2
    can = [True] + [False] * target
    C = "can[s] (some subset sums to s)"
    v.array(C, can)
    v.step(at="can = [True] + [False] * target", say=f"The total is {total}, so each half must sum to {target}. If one "
           f"subset reaches {target}, the rest does too. Start with only the empty subset: sum 0.")
    for i, x in enumerate(nums):
        new = []
        for s in range(target, x - 1, -1):
            if can[s - x] and not can[s]:
                can[s] = True
                new.append(s)
        new.sort()
        v.step(at="for s in range(target, x - 1, -1):", say=f"Add {x} to every sum reachable before it"
               + (f": new sum{'s' if len(new) > 1 else ''} {', '.join(map(str, new))}." if new else ": no new sums up to the target.")
               + " Going from high s to low means each update reads sums that don't include this " + str(x) + " yet.",
               pointers={"nums": {"x": i}}, marks={C: {s: "insert" for s in new}, "nums": {i: "active"}})
        if can[target]:
            break
    v.step(at="return can[target]", say=(f"A subset sums to {target}: the array splits into two equal halves."
           if can[target] else f"No subset reaches {target}: no equal split."),
           marks={C: {target: "match" if can[target] else "miss"}})
    return can[target]
