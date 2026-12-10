def visualize(v, amount, coins):
    ways = [1] + [0] * amount
    W = "ways[a] (combinations making a)"
    v.array(W, ways)
    v.step(at="ways = [1] + [0] * amount", say="With no coins yet, only amount 0 can be made (by taking nothing): 1 way.")
    used = []
    for c in coins:
        used.append(c)
        changed = []
        for a in range(c, amount + 1):
            if ways[a - c]:
                changed.append(a)
            ways[a] += ways[a - c]
        v.step(at="ways[a] += ways[a - c]", say=f"Allow coin {c}. Going up from {c}, ways[a] gains ways[a − {c}]: every "
               f"combination for a − {c} plus one more {c}. Since ways[a − {c}] already includes combinations with {c}, "
               f"any number of {c}s is covered. Now using coins {used}.",
               marks={W: {a: "insert" for a in changed}}, vars={"coin": c})
    v.step(at="return ways[amount]", say=f"{ways[amount]} combination" + ("" if ways[amount] == 1 else "s")
           + f" make {amount}. Coins were added one kind at a time, so each combination is counted once, in coin order.",
           marks={W: {amount: "match"}})
    return ways[amount]
