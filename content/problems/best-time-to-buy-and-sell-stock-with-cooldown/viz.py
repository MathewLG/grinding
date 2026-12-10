def visualize(v, prices):
    v.array("prices", prices)
    NEG = float("-inf")
    hold, sold, rest = NEG, 0, 0
    rows = [["day", "hold", "sold", "rest"]]
    G = "best profit at the end of each day, by state"
    v.grid(G, rows)
    fmt = lambda x: "−∞" if x == NEG else x
    v.step(at='hold, sold, rest = float("-inf"), 0, 0', say="Three states at the end of a day: holding a share, having "
           "just sold (so tomorrow is a cooldown), or free to buy. Before day 0 you can't be holding anything.",
           vars={"hold": "−∞", "sold": 0, "rest": 0})
    for d, p in enumerate(prices):
        nh, ns, nr = max(hold, rest - p), hold + p, max(rest, sold)
        bought = rest - p > hold
        say = (f"Day {d}, price {p}. hold: keep the share ({fmt(hold)}) or buy from a free day ({rest} − {p} = {rest - p})"
               f" → {fmt(nh)}. sold: sell the held share → {fmt(hold)} + {p} = {fmt(ns)}. rest: stay free ({rest}) or "
               f"cool down after yesterday's sale ({sold}) → {nr}.")
        hold, sold, rest = nh, ns, nr
        rows.append([d, fmt(hold), fmt(sold), rest])
        v.step(at="hold, sold, rest = max(hold, rest - p)", say=say, pointers={"prices": {"day": d}},
               vars={"hold": fmt(hold), "sold": fmt(sold), "rest": rest},
               marks={G: {(d + 1, 1): "insert" if bought else "active", (d + 1, 2): "insert", (d + 1, 3): "insert"}})
    ans = max(sold, rest)
    v.step(at="return max(sold, rest)", say=f"Ending while holding a share is never best, so the answer is the better of "
           f"sold ({fmt(sold)}) and rest ({rest}): {ans}.", vars={"hold": fmt(hold), "sold": fmt(sold), "rest": rest})
    return ans
