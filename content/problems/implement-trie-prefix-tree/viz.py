class _Node:
    def __init__(self):
        self.children = {}
        self.end = False


def visualize(v, ops, args):
    root = _Node()
    v.trie("trie", root)
    word = []
    v.array("word", word)
    out = [None]
    v.step(at="self.root = TrieNode()",
           say="An empty trie is a single root node. Each stored word will be a path of characters going down from it.",
           pointers={"trie": {"node": root}})

    def walk(s, verb):
        node = root
        word[:] = list(s)
        for i, ch in enumerate(s):
            if ch not in node.children:
                v.step(at="return None  # the path breaks",
                       say=f"{verb} {s!r}: after {s[:i]!r} there is no '{ch}' child, so no stored word starts with {s[:i + 1]!r}.",
                       pointers={"trie": {"node": node}, "word": {"i": i}}, marks={"word": {i: "miss"}})
                return None
            node = node.children[ch]
        return node

    for op, a in zip(ops[1:], args[1:]):
        if op == "insert":
            w = a[0]
            word[:] = list(w)
            node = root
            new = []
            for ch in w:
                if ch not in node.children:
                    node.children[ch] = _Node()
                    new.append(node.children[ch])
                node = node.children[ch]
            node.end = True
            shared = len(w) - len(new)
            v.step(at="node.end = True  # the word ends here",
                   say=(f"insert({w!r}): " + (f"the first {shared} character(s) reuse existing nodes; " if shared else "")
                        + (f"{len(new)} new node(s) extend the path. " if new else "the whole path already existed. ")
                        + "Mark the last node as the end of a word (double ring)."),
                   pointers={"trie": {"node": node}}, marks={"trie": {**{x: "insert" for x in new}}})
            out.append(None)
        elif op == "search":
            node = walk(a[0], "search")
            ans = node is not None and node.end
            if node is not None:
                v.step(at="return node is not None and node.end",
                       say=(f"search({a[0]!r}): the path exists and its last node ends a word, so True." if ans else
                            f"search({a[0]!r}): the path exists, but no word ends there: {a[0]!r} is only a prefix. False."),
                       pointers={"trie": {"node": node}}, marks={"trie": {node: "hit" if ans else "miss"}})
            out.append(ans)
        else:
            node = walk(a[0], "startsWith")
            if node is not None:
                v.step(at="return self._walk(prefix) is not None",
                       say=f"startsWith({a[0]!r}): the whole path exists, so some stored word starts with it. True.",
                       pointers={"trie": {"node": node}}, marks={"trie": {node: "hit"}})
            out.append(node is not None)
    return out
