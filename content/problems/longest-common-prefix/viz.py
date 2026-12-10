def visualize(v, strs):
    v.array("strs", strs)
    first = strs[0]
    v.array("first", first)
    v.step(at="first = strs[0]",
           say=f"The answer can't be longer than any string, so test the letters of \"{first}\" one column at a time.")
    for i, ch in enumerate(first):
        v.step(at="for i, ch in enumerate(first)", say=f"Column {i}: does every string have '{ch}' here?",
               pointers={"first": {"i": i}}, vars={"i": i, "ch": ch})
        for k, s in enumerate(strs[1:], start=1):
            if i == len(s) or s[i] != ch:
                why = f"\"{s}\" ends before column {i}" if i == len(s) else f"\"{s}\" has '{s[i]}' instead"
                v.step(at="return first[:i]", say=f"{why}. The common prefix stops here: \"{first[:i]}\".",
                       pointers={"first": {"i": i}}, marks={"strs": {k: "mismatch"}, "first": {i: "mismatch"}}, vars={"i": i, "ch": ch})
                return first[:i]
        v.step(at="if i == len(s) or s[i] != ch",
               say=f"All {len(strs)} strings have '{ch}' at column {i}. The prefix grows to \"{first[:i + 1]}\".",
               pointers={"first": {"i": i}}, marks={"first": {i: "match"}}, vars={"i": i, "ch": ch})
    v.step(at="every column matched", say=f"Every column of \"{first}\" matched, so the whole first string is the common prefix.")
    return first
