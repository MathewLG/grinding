class _Node:
    def __init__(self):
        self.children = {}
        self.end = False
        self.word = None


def visualize(v, words):
    root = _Node()
    v.trie("trie", root)
    for w in words:
        node = root
        for ch in w:
            node = node.children.setdefault(ch, _Node())
        node.end = True
        node.word = w
    v.step(at='node["$"] = w  # the word that ends here',
           say=f"Insert all {len(words)} words. A word can be built one letter at a time exactly when every node on its path is the end of some word.")
    best = ""
    stack = [root]
    while stack:
        node = stack.pop()
        for ch in sorted(node.children, reverse=True):
            child = node.children[ch]
            if child.end:
                w = child.word
                better = len(w) > len(best) or (len(w) == len(best) and w < best)
                if better:
                    best = w
                v.step(at='if "$" in child:  # only step onto nodes that finish a word',
                       say=f"'{w}' is a word and every shorter prefix on its path was one too. {'New best' if better else 'Not better than'} '{best}'.",
                       pointers={"trie": {"node": child}}, vars={"best": best})
                stack.append(child)
    v.step(at="return best", say=f"The longest word buildable letter by letter (smallest alphabetically among ties): '{best}'.", vars={"best": best})
    return best
