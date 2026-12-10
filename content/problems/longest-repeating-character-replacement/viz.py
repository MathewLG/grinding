def visualize(v, s, k):
    v.array("s", s)
    count = v.map("count", {})
    l = 0
    best = 0
    v.step(at="count = {}",
           say=f"A window is fine if we can make it one letter with at most k = {k} replacements: "
               "window length − (count of its most common letter) ≤ k.",
           vars={"l": l, "best": best})
    for r, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1
        length = r - l + 1
        top = max(count.values())
        v.step(at="count[ch] = count.get(ch, 0) + 1",
               say=f"Add s[{r}] = {ch!r}. Window s[{l}..{r}] has length {length}; its most common letter appears {top} times, "
                   f"so {length - top} letter(s) would need replacing.",
               pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]}, marks={"count": {ch: "insert"}},
               vars={"l": l, "r": r, "need": length - top, "best": best})
        while (r - l + 1) - max(count.values()) > k:
            gone = s[l]
            count[gone] -= 1
            l += 1
            v.step(at="count[s[l]] -= 1",
                   say=f"That's more than k = {k}. Drop s[{l - 1}] = {gone!r} from the left. Now the window needs "
                       f"{(r - l + 1) - max(count.values())} replacement(s).",
                   pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]}, marks={"count": {gone: "skip"}},
                   vars={"l": l, "r": r, "need": (r - l + 1) - max(count.values()), "best": best})
        prev = best
        best = max(best, r - l + 1)
        if best > prev:
            v.step(at="best = max(best, r - l + 1)", say=f"Valid window of length {r - l + 1}: new best.",
                   pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]}, vars={"l": l, "r": r, "best": best})
    v.step(at="return best", say=f"Longest window that becomes one repeated letter with ≤ {k} replacements: {best}.",
           vars={"best": best})
    return best
