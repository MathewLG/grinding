def visualize(v, s):
    v.array("s", s)
    stack = v.stack("stack", [])
    saved = []
    cur = ""
    k = 0
    v.step(at="stack = []", say="cur is the decoded text of the group we're inside; k is the number being read. '[' saves both; ']' restores them.",
           vars={"cur": cur, "k": k})
    for i, ch in enumerate(s):
        p = {"s": {"i": i}}
        if ch.isdigit():
            k = k * 10 + int(ch)
            v.step(at="k = k * 10 + int(ch)  # counts can have several digits", say=f"Digit '{ch}': the count so far is {k}.", pointers=p, vars={"cur": cur, "k": k})
        elif ch == "[":
            stack.append(f"({cur!r}, {k})")
            saved.append((cur, k))
            v.step(at="stack.append((cur, k))  # save what came before this group",
                   say=f"'[' opens a group repeated {k} times. Save the text before it ({cur!r}) and the count, then start fresh.",
                   pointers=p, marks={"stack": {len(stack) - 1: "push"}}, vars={"cur": "", "k": 0})
            cur, k = "", 0
        elif ch == "]":
            stack.pop()
            prev, times = saved.pop()
            new = prev + cur * times
            v.step(at="cur = prev + cur * times",
                   say=f"']' closes the group: repeat {cur!r} {times} time(s) and append it to the saved text {prev!r}, giving {new!r}.",
                   pointers=p, vars={"cur": new, "k": 0})
            cur = new
        else:
            cur += ch
            v.step(at="cur += ch", say=f"Letter '{ch}' joins the current text: {cur!r}.", pointers=p, vars={"cur": cur, "k": k})
    v.step(at="return cur", say=f"Decoded: {cur!r}.", vars={"cur": cur})
    return cur
