def visualize(v, s, t):
    v.array("s", s)
    v.array("t", t)
    i = 0
    v.step(at="i = 0", say="i points at the next letter of s we still need to find in t.", pointers={"s": {"i": 0}} if s else None)
    for j, ch in enumerate(t):
        if i < len(s) and s[i] == ch:
            i += 1
            v.step(at="i += 1", say=f"t[{j}] = '{ch}' is the letter we need (s[{i - 1}]). Take it and move on to s[{i}].",
                   pointers={"s": {"i": min(i, max(0, len(s) - 1))}, "t": {"j": j}}, marks={"t": {j: "match"}, "s": {i - 1: "done"}}, vars={"i": i, "ch": ch})
        else:
            need = f"'{s[i]}'" if i < len(s) else "nothing more"
            v.step(at="if i < len(s) and s[i] == ch", say=f"t[{j}] = '{ch}' isn't what we need ({need}). Skip it.",
                   pointers={"s": {"i": min(i, max(0, len(s) - 1))}, "t": {"j": j}}, marks={"t": {j: "skip"}}, vars={"i": i, "ch": ch})
    ok = i == len(s)
    v.step(at="return i == len(s)",
           say=(f"All {len(s)} letters of s were found in order. It's a subsequence." if ok else f"Only {i} of {len(s)} letters were found in order. Not a subsequence."))
    return ok
