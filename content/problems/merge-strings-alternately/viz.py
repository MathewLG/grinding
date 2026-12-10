def visualize(v, word1, word2):
    v.array("word1", word1)
    v.array("word2", word2)
    out = []
    v.array("out", out)
    i = 0
    v.step(at="i = 0", say="i is the position we take from both words in this round: word1 first, then word2.")
    while i < len(word1) or i < len(word2):
        p = {}
        if i < len(word1):
            p["word1"] = {"i": i}
        if i < len(word2):
            p["word2"] = {"i": i}
        if i < len(word1):
            out.append(word1[i])
            v.step(at="out.append(word1[i])", say=f"Round {i}: word1[{i}] = '{word1[i]}' goes first.",
                   pointers=p, marks={"word1": {i: "push"}}, vars={"i": i})
        else:
            v.step(at="if i < len(word1):", say=f"word1 has only {len(word1)} letters, so round {i} takes nothing from it.",
                   pointers=p, vars={"i": i})
        if i < len(word2):
            out.append(word2[i])
            v.step(at="out.append(word2[i])", say=f"Then word2[{i}] = '{word2[i]}'. out is now \"{''.join(out)}\".",
                   pointers=p, marks={"word2": {i: "push"}}, vars={"i": i})
        else:
            v.step(at="if i < len(word2):", say=f"word2 has only {len(word2)} letters, so the rest of word1 is copied one letter per round.",
                   pointers=p, vars={"i": i})
        i += 1
    res = "".join(out)
    v.step(at='return "".join(out)', say=f"Both words are used up. The merged string is \"{res}\".")
    return res
