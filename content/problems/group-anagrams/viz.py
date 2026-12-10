def visualize(v, strs):
    v.array("strs", strs)
    groups = v.map("groups", {})
    v.step(at="groups = defaultdict(list)",
           say="Anagrams contain the same letters, so sorting their letters gives the same string. "
               "We'll use that sorted string as a signature and bucket words by it.")
    for i, word in enumerate(strs):
        key = "".join(sorted(word))
        hit = key in groups
        v.step(at='key = "".join(sorted(word))',
               say=f"strs[{i}] = {word!r}. Sorted letters: {key!r}. "
                   + (f"That signature already has a bucket." if hit else f"No bucket for {key!r} yet."),
               pointers={"strs": {"i": i}}, marks={"groups": {key: "hit"}} if hit else None,
               vars={"word": word, "key": key})
        if key not in groups:
            groups[key] = []
        groups[key].append(word)
        v.step(at="groups[key].append(word)",
               say=f"Add {word!r} to the {key!r} bucket. It now holds {len(groups[key])} word(s).",
               pointers={"strs": {"i": i}}, marks={"groups": {key: "insert"}, "strs": {i: "done"}},
               vars={"word": word, "key": key})
    out = [list(g) for g in groups.values()]
    v.step(at="return list(groups.values())",
           say=f"Every word is in exactly one bucket. The {len(out)} bucket(s) are the answer.")
    return out
