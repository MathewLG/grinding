def visualize(v, gas, cost):
    n = len(gas)
    D = "gas − cost"
    diff = [g - c for g, c in zip(gas, cost)]
    v.array("gas", gas)
    v.array("cost", cost)
    v.array(D, diff)
    total = sum(diff)
    if total < 0:
        v.step(at="return -1  # not enough fuel in total: no start can work",
               say=f"In total the stations give {sum(gas)} gas but the trip costs {sum(cost)}. Whatever the start, "
                   f"the tank would end at {total} < 0, so no start works.", vars={"total": total})
        return -1
    v.step(at="if sum(gas) < sum(cost):", say=f"Total gas {sum(gas)} ≥ total cost {sum(cost)}, so some start works. "
           "One pass finds it.", vars={"total": total})
    start = tank = 0
    for i in range(n):
        tank += diff[i]
        if tank < 0:
            v.step(at="start = i + 1", say=f"Tank drops to {tank} after station {i}: starting at {start} fails here. " +
                   (f"Any station between {start} and {i} would arrive with even less (we reached it with tank ≥ 0), "
                    f"so the next" if i > start else "The next") + f" candidate is {i + 1}.", pointers={D: {"i": i}}, ranges={D: [start, i]},
                   marks={D: {i: "miss"}}, vars={"tank": tank, "start": i + 1})
            start, tank = i + 1, 0
        else:
            v.step(at="tank += gas[i] - cost[i]", say=f"At station {i} the tank changes by {diff[i]} to {tank} ≥ 0: "
                   f"starting at {start} still works so far.", pointers={D: {"i": i}}, ranges={D: [start, i]},
                   marks={D: {i: "active"}}, vars={"tank": tank, "start": start})
    v.step(at="return start", say=f"Start {start} reaches the end with tank {tank}. The stations before it add {total - tank}, "
           f"and {tank} + ({total - tank}) = {total} ≥ 0, so the wrap-around is safe too.", marks={D: {start: "match"}},
           vars={"start": start})
    return start
