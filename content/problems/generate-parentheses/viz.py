def visualize(v, n):
    out = v.array("out", [])
    path = v.stack("path", [])
    v.step(at="build(0, 0)",
           say=f"Build strings of {n} pair(s) one character at a time. Two rules keep every partial string fixable: "
               f"open at most {n} '(' in total, and only close when there's an unmatched '('.")

    def build(opened, closed):
        if len(path) == 2 * n:
            out.append("".join(path))
            v.step(at='out.append("".join(path))',
                   say=f"Length {2 * n} reached: {''.join(path)!r} is balanced. Record it.",
                   marks={"out": {len(out) - 1: "insert"}}, vars={"opened": opened, "closed": closed})
            return
        if opened < n:
            path.append("(")
            v.step(at='path.append("(")',
                   say=f"{opened} of {n} '(' used, so we may open another: {''.join(path)!r}.",
                   marks={"path": {len(path) - 1: "push"}}, vars={"opened": opened + 1, "closed": closed})
            build(opened + 1, closed)
            path.pop()
        if closed < opened:
            path.append(")")
            v.step(at='path.append(")")',
                   say=f"{opened - closed} '(' still unmatched, so ')' is allowed: {''.join(path)!r}.",
                   marks={"path": {len(path) - 1: "push"}}, vars={"opened": opened, "closed": closed + 1})
            build(opened, closed + 1)
            path.pop()

    build(0, 0)
    v.step(at="return out", say=f"All {len(out)} balanced strings, each built exactly once, with no dead ends explored.")
    return list(out)
