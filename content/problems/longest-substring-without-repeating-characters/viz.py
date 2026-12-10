def visualize(v, s):
    v.array("s", s)
    last = v.map("last", {})
    l = 0
    best = 0
    v.step(at="last = {}",
           say="Grow a window [l, r] of distinct characters. 'last' remembers where each character was seen most recently.",
           vars={"l": l, "best": best})
    for r, ch in enumerate(s):
        if ch in last and last[ch] >= l:
            old = last[ch]
            v.step(at="l = last[ch] + 1",
                   say=f"s[{r}] = {ch!r} already appears inside the window, at index {old}. Every window containing both copies is invalid, "
                       f"so jump l past it: l = {old + 1}.",
                   pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]},
                   marks={"s": {old: "mismatch", r: "mismatch"}, "last": {ch: "hit"}}, vars={"l": old + 1, "r": r, "best": best})
            l = old + 1
        elif ch in last:
            v.step(at="if ch in last and last[ch] >= l",
                   say=f"{ch!r} was seen at index {last[ch]}, but that's before l = {l}, outside the window. No conflict.",
                   pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]}, marks={"last": {ch: "skip"}},
                   vars={"l": l, "r": r, "best": best})
        last[ch] = r
        prev = best
        best = max(best, r - l + 1)
        v.step(at="best = max(best, r - l + 1)",
               say=f"Window s[{l}..{r}] = {s[l:r + 1]!r} has {r - l + 1} distinct characters. "
                   + (f"New best: {best}." if best > prev else f"Best stays {best}."),
               pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]}, marks={"last": {ch: "insert"}},
               vars={"l": l, "r": r, "best": best})
    v.step(at="return best", say=f"Each index entered the window once and l only moved forward: O(n). Answer: {best}.",
           vars={"best": best})
    return best
