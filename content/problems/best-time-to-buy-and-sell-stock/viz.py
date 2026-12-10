def visualize(v, prices):
    v.array("prices", prices)
    l = 0
    best = 0
    v.step(at="l = 0  # buy day",
           say=f"Buy on day 0 for {prices[0]} for now. l marks the cheapest day so far: the best day to have bought.",
           pointers={"prices": {"l": l}}, vars={"l": l, "best": best})
    for r in range(1, len(prices)):
        if prices[r] < prices[l]:
            v.step(at="l = r",
                   say=f"Day {r} costs {prices[r]}, cheaper than day {l} ({prices[l]}). Any later sale makes more money "
                       f"buying here, so move the buy day: l = {r}.",
                   pointers={"prices": {"l": l, "r": r}}, marks={"prices": {l: "skip", r: "active"}},
                   vars={"l": r, "r": r, "best": best})
            l = r
        else:
            profit = prices[r] - prices[l]
            prev = best
            best = max(best, profit)
            v.step(at="best = max(best, prices[r] - prices[l])",
                   say=f"Sell on day {r} at {prices[r]}: profit {prices[r]} − {prices[l]} = {profit}. "
                       + (f"New best: {best}." if best > prev else f"Best stays {best}."),
                   pointers={"prices": {"l": l, "r": r}}, ranges={"prices": [l, r]},
                   marks={"prices": {l: "match", r: "match"}} if best > prev else None,
                   vars={"l": l, "r": r, "profit": profit, "best": best})
    v.step(at="return best", say=f"One pass over the days. Maximum profit: {best}.", vars={"best": best})
    return best
