def visualize(v, s, t):
    v.array("s", s)
    v.array("t", t)
    s_to_t = v.map("s_to_t", {})
    t_to_s = v.map("t_to_s", {})
    v.step(at="s_to_t, t_to_s = {}, {}",
           say="Two maps: which t-letter each s-letter must become, and which s-letter each t-letter came from.")
    for i, (a, b) in enumerate(zip(s, t)):
        ptr = {"s": {"i": i}, "t": {"i": i}}
        if s_to_t.get(a, b) != b:
            v.step(at="if s_to_t.get(a, b) != b or t_to_s.get(b, a) != a",
                   say=f"'{a}' already maps to '{s_to_t[a]}', but here it lines up with '{b}'. One letter can't become two. Not isomorphic.",
                   pointers=ptr, marks={"s": {i: "mismatch"}, "t": {i: "mismatch"}, "s_to_t": {a: "miss"}}, vars={"a": a, "b": b})
            return False
        if t_to_s.get(b, a) != a:
            v.step(at="if s_to_t.get(a, b) != b or t_to_s.get(b, a) != a",
                   say=f"'{b}' is already the image of '{t_to_s[b]}', so '{a}' can't map to it too. Two letters can't become one. Not isomorphic.",
                   pointers=ptr, marks={"s": {i: "mismatch"}, "t": {i: "mismatch"}, "t_to_s": {b: "miss"}}, vars={"a": a, "b": b})
            return False
        known = a in s_to_t
        s_to_t[a] = b
        v.step(at="s_to_t[a] = b",
               say=(f"'{a}' → '{b}' again: consistent with before." if known else f"New pair: '{a}' → '{b}'. Remember it both ways."),
               pointers=ptr, marks={"s": {i: "match"}, "t": {i: "match"}, "s_to_t": {a: "hit" if known else "insert"}}, vars={"a": a, "b": b})
        t_to_s[b] = a
        v.step(at="t_to_s[b] = a", say=f"And '{b}' comes from '{a}'.",
               pointers=ptr, marks={"t_to_s": {b: "hit" if known else "insert"}}, vars={"a": a, "b": b})
    v.step(at="return True", say="Every position agreed with a one-to-one renaming of letters. Isomorphic.")
    return True
