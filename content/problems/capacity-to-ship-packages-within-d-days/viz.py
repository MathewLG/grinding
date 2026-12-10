def visualize(v, weights, days):
    v.array("weights", weights)

    def days_needed(cap):
        used, load = 1, 0
        for w in weights:
            if load + w > cap:
                used += 1
                load = 0
            load += w
        return used

    l, r = max(weights), sum(weights)
    v.step(at="l, r = max(weights), sum(weights)  # the heaviest package must fit; one day fits everything",
           say=f"The capacity is at least {l} (the heaviest package must fit) and {r} is always enough (everything in one day). Bigger capacity never needs more days, so binary search [{l}, {r}].",
           vars={"l": l, "r": r, "days": days})
    while l < r:
        mid = (l + r) // 2
        need = days_needed(mid)
        if need <= days:
            v.step(at="r = mid  # mid is enough; try smaller",
                   say=f"Capacity {mid}: loading greedily in order takes {need} day(s) ≤ {days}. It works; maybe something smaller does too. r = {mid}.",
                   vars={"l": l, "r": mid, "mid": mid, "days needed": need})
            r = mid
        else:
            v.step(at="l = mid + 1", say=f"Capacity {mid}: it takes {need} days > {days}. Too small, and so is anything below. l = {mid + 1}.",
                   vars={"l": mid + 1, "r": r, "mid": mid, "days needed": need})
            l = mid + 1
    v.step(at="return l", say=f"The smallest capacity that ships everything in {days} day(s) is {l}.", vars={"l": l})
    return l
