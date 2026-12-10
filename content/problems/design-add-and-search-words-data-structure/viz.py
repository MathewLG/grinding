class _Node:
    def __init__(self):
        self.children = {}
        self.end = False


def visualize(v, ops, args):
    root = _Node()
    v.trie("trie", root)
    pat = []
    v.array("pattern", pat)
    out = [None]
    v.step(at="self.root = TrieNode()", say="Words go into a trie. A search pattern may contain '.', which matches any one letter.",
           pointers={"trie": {"node": root}})
    for op, a in zip(ops[1:], args[1:]):
        if op == "addWord":
            node = root
            for ch in a[0]:
                node = node.children.setdefault(ch, _Node())
            node.end = True
            pat[:] = list(a[0])
            v.step(at="node.end = True", say=f"addWord({a[0]!r}): walk/create its path and mark the last node as a word end.",
                   pointers={"trie": {"node": node}}, marks={"trie": {node: "insert"}})
            out.append(None)
            continue
        word = a[0]
        pat[:] = list(word)
        tried = {}
        frames = [0]

        def dfs(node, i):
            if i == len(word):
                tried[node] = "hit" if node.end else "miss"
                if frames[0] < 40:
                    frames[0] += 1
                    v.step(at="return node.end  # the whole pattern",
                           say=(f"The pattern is used up here; this node ends a word, so it matches." if node.end else
                                f"The pattern is used up here, but no word ends at this node: this branch fails."),
                           pointers={"trie": {"node": node}}, marks={"trie": dict(tried)})
                return node.end
            ch = word[i]
            if ch == ".":
                if frames[0] < 40:
                    frames[0] += 1
                    v.step(at="return any(dfs(child, i + 1) for child in node.children.values())",
                           say=(f"Position {i} is '.', so try every child ({', '.join(sorted(node.children)) or 'none'}) and "
                                f"stop at the first branch that matches the rest."),
                           pointers={"trie": {"node": node}, "pattern": {"i": i}}, marks={"trie": dict(tried)})
                return any(dfs(c, i + 1) for _, c in sorted(node.children.items()))
            child = node.children.get(ch)
            if child is None:
                tried[node] = "miss"
                if frames[0] < 40:
                    frames[0] += 1
                    v.step(at="child = node.children.get(ch)",
                           say=f"Position {i} needs '{ch}', and this node has no '{ch}' child: this branch fails.",
                           pointers={"trie": {"node": node}, "pattern": {"i": i}}, marks={"trie": dict(tried), "pattern": {i: "miss"}})
                return False
            return dfs(child, i + 1)
        ans = dfs(root, 0)
        v.step(at="return dfs(self.root, 0)", say=f"search({word!r}) is {ans}.", marks={"trie": dict(tried)})
        out.append(ans)
    return out
