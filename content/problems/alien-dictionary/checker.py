def check(inp, expected, actual):
    words = inp["words"]
    if expected == "":
        return actual == ""
    letters = {ch for w in words for ch in w}
    if not isinstance(actual, str) or len(actual) != len(letters) or set(actual) != letters:
        return False
    pos = {ch: i for i, ch in enumerate(actual)}
    for w1, w2 in zip(words, words[1:]):
        for a, b in zip(w1, w2):
            if a != b:
                if pos[a] > pos[b]:
                    return False
                break
    return True
