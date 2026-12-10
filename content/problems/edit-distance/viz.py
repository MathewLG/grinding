def visualize(v, word1, word2):
    m, n = len(word1), len(word2)
    dp = [[""] * (n + 1) for _ in range(m + 1)]
    G = "dp[i][j]: edits turning word1[:i] into word2[:j]"
    v.dp(G, dp, rows=["ε"] + list(word1), cols=["ε"] + list(word2))
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    v.step(at="dp[0][j] = j  # insert all", say=f'Rows follow "{word1}", columns "{word2}". Turning a prefix into the '
           f"empty string takes one delete per letter (column ε); building a prefix from nothing takes one insert per "
           f"letter (row ε).", marks={G: {**{(i, 0): "insert" for i in range(m + 1)}, **{(0, j): "insert" for j in range(n + 1)}}})
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            a, b = word1[i - 1], word2[j - 1]
            if a == b:
                dp[i][j] = dp[i - 1][j - 1]
                say = f'"{word1[:i]}" → "{word2[:j]}": both end in {a}, so keep it: same as without it, {dp[i][j]}.'
                src = (i - 1, j - 1)
            else:
                rep, dele, ins = dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1]
                dp[i][j] = 1 + min(rep, dele, ins)
                say = (f'"{word1[:i]}" → "{word2[:j]}": {a} ≠ {b}. Replace {a} with {b} (1 + {rep}), delete {a} (1 + {dele}) '
                       f"or insert {b} (1 + {ins}). Best: {dp[i][j]}.")
                best = min(rep, dele, ins)
                src = (i - 1, j - 1) if rep == best else (i - 1, j) if dele == best else (i, j - 1)
            v.step(at="if word1[i - 1] == word2[j - 1]:", say=say, marks={G: {(i, j): "insert"}}, deps={G: {(i, j): [src]}})
    v.step(at="return dp[m][n]", say=f'Turning "{word1}" into "{word2}" takes at least {dp[m][n]} edit'
           + ("" if dp[m][n] == 1 else "s") + ".", marks={G: {(m, n): "match"}})
    return dp[m][n]
