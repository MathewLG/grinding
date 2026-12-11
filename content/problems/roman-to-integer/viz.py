def visualize(v, s):
    value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    v.array("s", list(s))
    total = 0
    v.step(at="total = 0", say="Read left to right. Symbols normally add up, largest first. When a symbol is smaller than the "
           "one after it (I before V, X before C...), it's subtracted instead.", vars={"total": 0})
    for i, ch in enumerate(s):
        nxt = s[i + 1] if i + 1 < len(s) else None
        if nxt and value[ch] < value[nxt]:
            total -= value[ch]
            v.step(at="total -= value[ch]", say=f"{ch} ({value[ch]}) comes before the larger {nxt} ({value[nxt]}): subtract it. "
                   f"Total {total}.", pointers={"s": {"i": i}}, marks={"s": {i: "miss"}}, vars={"total": total})
        else:
            total += value[ch]
            why = f"isn't smaller than the next symbol {nxt}" if nxt else "is the last symbol"
            v.step(at="total += value[ch]", say=f"{ch} ({value[ch]}) {why}: add it. Total {total}.",
                   pointers={"s": {"i": i}}, marks={"s": {i: "hit"}}, vars={"total": total})
    v.step(at="return total", say=f"{s} = {total}.", vars={"total": total})
    return total
