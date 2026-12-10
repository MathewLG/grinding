def visualize(v, text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    G = "dp[i][j]: LCS of text1[:i] and text2[:j]"
    v.dp(G, dp, rows=["ε"] + list(text1), cols=["ε"] + list(text2))
    v.step(at="dp = [[0] * (n + 1)", say=f"Row ε and column ε are empty prefixes: nothing in common, 0. Rows follow "
           f'"{text1}", columns "{text2}".')
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                say = (f'"{text1[:i]}" vs "{text2[:j]}": both end in {text1[i - 1]}. Use it: 1 + the LCS without both '
                       f"last letters ({dp[i - 1][j - 1]}) = {dp[i][j]}.")
                mk, src = "match", [(i - 1, j - 1)]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                say = (f'"{text1[:i]}" vs "{text2[:j]}": last letters {text1[i - 1]} and {text2[j - 1]} differ, so one of '
                       f"them isn't used: max({dp[i - 1][j]}, {dp[i][j - 1]}) = {dp[i][j]}.")
                mk, src = "insert", [(i - 1, j), (i, j - 1)]
            v.step(at="if text1[i - 1] == text2[j - 1]:", say=say, marks={G: {(i, j): mk}}, deps={G: {(i, j): src}})
    v.step(at="return dp[m][n]", say=f"The longest common subsequence has length {dp[m][n]}.", marks={G: {(m, n): "match"}})
    return dp[m][n]
