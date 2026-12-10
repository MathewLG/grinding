def visualize(v, s, wordDict):
    words = set(wordDict)
    lengths = sorted({len(w) for w in words})
    v.array("s", list(s))
    ok = [True] + [False] * len(s)
    O = "ok[i] (first i letters split into words)"
    v.array(O, ok)
    v.step(at="ok = [True] + [False] * len(s)", say=f"ok[0] is True: the empty prefix needs no words. Words: "
           f"{sorted(words)}.")
    for i in range(1, len(s) + 1):
        hit = None
        for n in lengths:
            if n <= i and ok[i - n] and s[i - n:i] in words:
                hit = n
                break
        ok[i] = hit is not None
        if hit:
            before = i - hit
            rest = (f"the {before} letter{'' if before == 1 else 's'} before it can be split (ok[{before}] is True)" if before
                    else "it starts the string (ok[0] is True)")
            say = (f"First {i} letter{'' if i == 1 else 's'}: the last word can be \"{s[before:i]}\", and {rest}. "
                   f"ok[{i}] = True.")
            mk = {O: {i: "insert", i - hit: "active"}, "s": {j: "match" for j in range(i - hit, i)}}
        else:
            tried = [f'"{s[i - n:i]}"' for n in lengths if n <= i]
            say = (f"First {i} letter{'' if i == 1 else 's'}: no word ending here (" + ", ".join(tried) + ") follows a prefix that splits. "
                   f"ok[{i}] = False.")
            mk = {O: {i: "miss"}}
        v.step(at="ok[i] = any(", say=say, marks=mk)
    v.step(at="return ok[len(s)]", say=(f'"{s}" splits into dictionary words.' if ok[-1] else
           f'"{s}" can\'t be split into dictionary words.'), marks={O: {len(s): "match" if ok[-1] else "miss"}})
    return ok[-1]
