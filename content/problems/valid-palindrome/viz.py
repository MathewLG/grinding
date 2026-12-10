def visualize(v, s):
    v.array("s", s)
    l, r = 0, len(s) - 1
    skipped = {}
    done = {}
    v.step(at="l, r = 0, len(s) - 1",
           say="Put one pointer at each end. A palindrome reads the same from both sides, so compare outside-in.",
           pointers={"s": {"l": l, "r": r}} if s else None, vars={"l": l, "r": r})
    while l < r:
        while l < r and not s[l].isalnum():
            skipped[l] = "skip"
            l += 1
            v.step(at="while l < r and not s[l].isalnum()",
                   say=f"s[{l - 1}] = {s[l - 1]!r} isn't a letter or digit: skip it, l → {l}.",
                   pointers={"s": {"l": l, "r": r}}, marks={"s": {**skipped, **done}}, vars={"l": l, "r": r})
        while l < r and not s[r].isalnum():
            skipped[r] = "skip"
            r -= 1
            v.step(at="while l < r and not s[r].isalnum()",
                   say=f"s[{r + 1}] = {s[r + 1]!r} isn't a letter or digit: skip it, r → {r}.",
                   pointers={"s": {"l": l, "r": r}}, marks={"s": {**skipped, **done}}, vars={"l": l, "r": r})
        if s[l].lower() != s[r].lower():
            v.step(at="if s[l].lower() != s[r].lower()",
                   say=f"Compare {s[l]!r} and {s[r]!r} ignoring case: they differ, so it's not a palindrome.",
                   pointers={"s": {"l": l, "r": r}}, marks={"s": {**skipped, **done, l: "mismatch", r: "mismatch"}},
                   vars={"l": l, "r": r})
            return False
        done[l] = done[r] = "match"
        v.step(at="if s[l].lower() != s[r].lower()",
               say=f"{s[l]!r} and {s[r]!r} match (ignoring case). Move both pointers inward.",
               pointers={"s": {"l": l, "r": r}}, marks={"s": {**skipped, **done}}, vars={"l": l, "r": r})
        l += 1
        r -= 1
    v.step(at="return True", say="The pointers met without a mismatch: it reads the same both ways. Palindrome.",
           marks={"s": {**skipped, **done}}, vars={"l": l, "r": r})
    return True
