class _Node:
    def __init__(self):
        self.children = {}
        self.end = False


def visualize(v, dictionary, sentence):
    root = _Node()
    v.trie("trie", root)
    for r in dictionary:
        node = root
        for ch in r:
            node = node.children.setdefault(ch, _Node())
        node.end = True
    v.step(at='node["$"] = True  # a root ends here',
           say=f"Put the roots {dictionary} in a trie. A marked node means 'a root ends here'.")
    words = sentence.split()
    out = []
    shown = v.array("words", list(words))
    for k, w in enumerate(words):
        node = root
        rep = w
        for i, ch in enumerate(w):
            if ch not in node.children:
                v.step(at="return word  # no root is a prefix of word",
                       say=f"'{w}': after '{w[:i]}' the trie has no '{ch}', so no root is a prefix. Keep the word.",
                       pointers={"trie": {"node": node}, "words": {"w": k}}, marks={"words": {k: "miss"}})
                break
            node = node.children[ch]
            if node.end:
                rep = w[:i + 1]
                v.step(at="return word[:i + 1]  # the first root we meet is the shortest",
                       say=f"'{w}': walking down, '{rep}' is the first root on the path. Any other root that fits would be longer, so replace the word with '{rep}'.",
                       pointers={"trie": {"node": node}, "words": {"w": k}}, marks={"words": {k: "hit"}})
                shown[k] = rep
                break
        else:
            v.step(at="return word  # the word ended before any root did", say=f"'{w}' ran out of letters before reaching a root. Keep it.",
                   pointers={"words": {"w": k}}, marks={"words": {k: "miss"}})
        out.append(rep)
    res = " ".join(out)
    v.step(at='return " ".join(shortest_root(w) for w in sentence.split())', say=f"Result: \"{res}\".")
    return res
