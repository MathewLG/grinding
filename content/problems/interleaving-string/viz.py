def visualize(v, s1, s2, s3):
    m, n = len(s1), len(s2)
    if m + n != len(s3):
        v.step(at="return False  # every letter", say=f"{m} + {n} letters can't make {len(s3)}: False.")
        return False
    ok = [[False] * (n + 1) for _ in range(m + 1)]
    ok[0][0] = True
    T = [["", "ε"] + list(s2)] + [[("ε" if i == 0 else s1[i - 1])] + ["·"] * (n + 1) for i in range(m + 1)]
    T[1][1] = "T"
    G = "ok[i][j]: s1[:i] + s2[:j] interleave into s3[:i + j]"
    v.grid(G, T)
    v.step(at="ok[0][0] = True", say=f'Rows use letters of s1 = "{s1}", columns letters of s2 = "{s2}". Two empty prefixes '
           f"interleave into the empty prefix of s3: True.", marks={G: {(1, 1): "match"}})
    for i in range(m + 1):
        for j in range(n + 1):
            if i == 0 and j == 0:
                continue
            k = i + j - 1
            from1 = i > 0 and ok[i - 1][j] and s1[i - 1] == s3[k]
            from2 = j > 0 and ok[i][j - 1] and s2[j - 1] == s3[k]
            ok[i][j] = from1 or from2
            T[i + 1][j + 1] = "T" if ok[i][j] else "F"
            if from1:
                why = f"s1's letter {s1[i - 1]} matches s3[{k}] and the cell above is True"
            elif from2:
                why = f"s2's letter {s2[j - 1]} matches s3[{k}] and the cell to the left is True"
            else:
                why = f"neither s1 nor s2 can supply s3[{k}] = {s3[k]} after a True cell"
            v.step(at="if i > 0 and ok[i - 1][j] and s1[i - 1] == s3[i + j - 1]:",
                   say=f's1[:{i}] + s2[:{j}] → s3[:{i + j}] = "{s3[:i + j]}": {why}. {"True" if ok[i][j] else "False"}.',
                   marks={G: {(i + 1, j + 1): "insert" if ok[i][j] else "miss",
                              **({(i, j + 1): "active"} if from1 else {}), **({(i + 1, j): "active"} if from2 and not from1 else {})}})
    v.step(at="return ok[m][n]", say=(f'"{s3}" is an interleaving of "{s1}" and "{s2}".' if ok[m][n] else
           f'"{s3}" is not an interleaving of "{s1}" and "{s2}".'), marks={G: {(m + 1, n + 1): "match" if ok[m][n] else "miss"}})
    return ok[m][n]
