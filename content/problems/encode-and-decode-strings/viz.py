def visualize(v, strs):
    v.array("strs", list(strs))
    encoded = "".join(f"{len(x)}#{x}" for x in strs)
    v.step(at='return "".join(f"{len(s)}#{s}" for s in strs)',
           say=f"Encode: write each string as its length, a '#', then the string itself. "
               + (" + ".join(repr(f'{len(x)}#{x}') for x in strs[:4]) + (" + …" if len(strs) > 4 else "") if strs else "No strings: the encoding is empty.")
               + " The length says exactly where each string ends, so its characters can be anything, even '#'.",
           vars={"encoded": encoded})
    enc = v.array("encoded", list(encoded))
    got = v.array("decoded", [])
    out, i = [], 0
    while i < len(encoded):
        j = encoded.index("#", i)
        length = int(encoded[i:j])
        v.step(at='j = s.index("#", i)',
               say=f"Decode from i = {i}: the digits up to the first '#' (at {j}) are {encoded[i:j]!r}, so the next string has {length} character(s).",
               pointers={"encoded": {"i": i, "j": j}}, ranges={"encoded": [i, j - 1]} if j > i else None,
               vars={"i": i, "j": j, "length": length})
        piece = encoded[j + 1:j + 1 + length]
        out.append(piece)
        got.append(piece)
        v.step(at="out.append(s[j + 1:j + 1 + length])",
               say=f"Take the {length} character(s) after the '#' without looking at them: {piece!r}. "
                   + (f"Next string starts at {j + 1 + length}." if j + 1 + length < len(encoded) else "That was the last one."),
               pointers={"encoded": {"j": j}}, ranges={"encoded": [j + 1, j + length]} if length else None,
               marks={"decoded": {len(out) - 1: "insert"}}, vars={"i": j + 1 + length, "length": length})
        i = j + 1 + length
    v.step(at="return out", say=f"Decoded {len(out)} string(s), identical to the input.", marks={"decoded": {k: "done" for k in range(len(out))}})
    return out
