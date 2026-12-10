def visualize(v, s):
    v.array("s", s)

    def is_pal(l, r, who):
        while l < r:
            if s[l] != s[r]:
                v.step(at="this deletion fails",
                       say=f"{who}: s[{l}] = '{s[l]}' and s[{r}] = '{s[r]}' differ again. That deletion doesn't work.",
                       pointers={"s": {"l": l, "r": r}}, marks={"s": {l: "mismatch", r: "mismatch"}}, vars={"l": l, "r": r})
                return False
            l, r = l + 1, r - 1
        v.step(at="the rest is a palindrome", say=f"{who}: the rest reads the same both ways.", vars={"l": l, "r": r})
        return True

    l, r = 0, len(s) - 1
    v.step(at="l, r = 0, len(s) - 1", say="Compare from both ends inward, as for an ordinary palindrome.",
           pointers={"s": {"l": l, "r": r}} if s else None)
    while l < r:
        if s[l] != s[r]:
            v.step(at="return is_pal(l + 1, r) or is_pal(l, r - 1)",
                   say=f"s[{l}] = '{s[l]}' ≠ s[{r}] = '{s[r]}'. One of them must be the deleted letter: try skipping the left one, then the right one.",
                   pointers={"s": {"l": l, "r": r}}, marks={"s": {l: "mismatch", r: "mismatch"}}, vars={"l": l, "r": r})
            return is_pal(l + 1, r, f"Skip s[{l}]") or is_pal(l, r - 1, f"Skip s[{r}]")
        v.step(at="both ends match",
               say=f"s[{l}] = s[{r}] = '{s[l]}'. Move both pointers inward.",
               pointers={"s": {"l": l, "r": r}}, marks={"s": {l: "match", r: "match"}}, vars={"l": l, "r": r})
        l, r = l + 1, r - 1
    v.step(at="no mismatch at all", say="The pointers met without a mismatch: it's already a palindrome.")
    return True
