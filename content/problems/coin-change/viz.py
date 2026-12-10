def visualize(v, coins, amount):
    INF = amount + 1
    fewest = [0] + [INF] * amount
    shown = [0] + ["∞"] * amount
    F = "fewest[a] (fewest coins for amount a)"
    v.dp(F, shown)
    v.step(at="fewest = [0] + [INF] * amount", say=f"Amount 0 needs 0 coins. Every other amount starts as unreachable (∞). "
           f"Build up from 1 to {amount} with coins {coins}.")
    for a in range(1, amount + 1):
        options = []
        for c in coins:
            if c <= a and fewest[a - c] + 1 < fewest[a]:
                fewest[a] = fewest[a - c] + 1
            if c <= a:
                options.append(f"coin {c} after {a - c} → " + ("∞" if fewest[a - c] >= INF else str(fewest[a - c] + 1)))
        shown[a] = fewest[a] if fewest[a] < INF else "∞"
        used = [a - c for c in coins if c <= a and fewest[a - c] + 1 == fewest[a]]
        v.step(at="if c <= a and fewest[a - c] + 1 < fewest[a]:", say=f"Amount {a}: the last coin is one of {coins}. "
               + ("; ".join(options) if options else "No coin is small enough") + ". "
               + (f"Best: {fewest[a]}." if fewest[a] < INF else "Unreachable."),
               marks={F: {a: "insert" if fewest[a] < INF else "miss"}},
               deps={F: {a: used[:1]}} if used else None)
    ans = fewest[amount] if fewest[amount] < INF else -1
    v.step(at="return fewest[amount] if", say=(f"{amount} can't be made from {coins}: -1." if ans == -1 else
           f"{amount} needs at least {ans} coin" + ("" if ans == 1 else "s") + "."), marks={F: {amount: "match" if ans >= 0 else "miss"}})
    return ans
