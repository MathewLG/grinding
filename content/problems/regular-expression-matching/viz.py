def visualize(v, s, p):
    m, n = len(s), len(p)
    ok = [[False] * (n + 1) for _ in range(m + 1)]
    ok[0][0] = True
    T = [["", "ε"] + list(p)] + [[("ε" if i == 0 else s[i - 1])] + ["·"] * (n + 1) for i in range(m + 1)]
    T[1][1] = "T"
    G = "ok[i][j]: s[:i] matched by p[:j]"
    v.grid(G, T)
    v.step(at="ok[0][0] = True", say=f'Rows follow s = "{s}", columns the pattern "{p}". The empty pattern matches the '
           f"empty string.", marks={G: {(1, 1): "match"}})
    for i in range(m + 1):
        for j in range(1, n + 1):
            if p[j - 1] == "*":
                zero = ok[i][j - 2]
                more = i > 0 and p[j - 2] in (s[i - 1], ".") and ok[i - 1][j]
                ok[i][j] = zero or more
                x = p[j - 2]
                why = (f"{x}* used zero times leaves p[:{j - 2}], which " + ("matches" if zero else "doesn't match")
                       + f' "{s[:i]}"')
                if i > 0 and p[j - 2] in (s[i - 1], "."):
                    why += f"; {x}* can also take {s[i - 1]}, which " + ("works" if ok[i - 1][j] else "doesn't help")
                mk = {(i + 1, j - 1): "active"} if zero else ({(i, j + 1): "active"} if more else {})
            elif i > 0 and p[j - 1] in (s[i - 1], "."):
                ok[i][j] = ok[i - 1][j - 1]
                why = f"{p[j - 1]} matches {s[i - 1]}; the rest must match without both"
                mk = {(i, j): "active"}
            else:
                why = (f"{p[j - 1]} can't match " + (s[i - 1] if i > 0 else "an empty string"))
                mk = {}
            T[i + 1][j + 1] = "T" if ok[i][j] else "F"
            if ok[i][j] or p[j - 1] == "*" or (i > 0 and p[j - 1] in (s[i - 1], ".")):
                v.step(at='if p[j - 1] == "*":', say=f'"{s[:i]}" vs "{p[:j]}": {why}. ' + ("True." if ok[i][j] else "False."),
                       marks={G: {(i + 1, j + 1): "insert" if ok[i][j] else "miss", **mk}})
    v.step(at="return ok[m][n]", say=(f'"{p}" matches all of "{s}".' if ok[m][n] else f'"{p}" doesn\'t match all of "{s}".'),
           marks={G: {(m + 1, n + 1): "match" if ok[m][n] else "miss"}})
    return ok[m][n]
